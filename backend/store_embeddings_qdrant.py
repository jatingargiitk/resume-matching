import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
from dotenv import load_dotenv
from qdrant_client import QdrantClient, models
from qdrant_client.http import models as rest
from qdrant_client.http.exceptions import UnexpectedResponse

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class QdrantStore:
    def __init__(self):
        # Initialize Qdrant with cloud credentials
        self.qdrant_url = os.getenv('QDRANT_URL')
        self.qdrant_api_key = os.getenv('QDRANT_API_KEY')
        
        if not self.qdrant_url or not self.qdrant_api_key:
            raise ValueError("QDRANT_URL and QDRANT_API_KEY must be set in environment variables")
        
        # Initialize Qdrant client
        self.client = QdrantClient(
            url=self.qdrant_url,
            api_key=self.qdrant_api_key,
            prefer_grpc=True  # Using gRPC for better performance
        )
        logger.info("Initialized Qdrant client")

    def ensure_collection_exists(self, collection_name: str, vector_size: int) -> bool:
        """Ensure collection exists, create if it doesn't"""
        try:
            # Check if collection exists
            self.client.get_collection(collection_name)
            logger.info(f"Collection {collection_name} already exists")
            return True
        except Exception:
            try:
                # Create new collection
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=models.VectorParams(
                        size=vector_size,
                        distance=models.Distance.COSINE
                    ),
                    optimizers_config=rest.OptimizersConfigDiff(
                        max_optimization_threads=2  # Set a specific value
                    )
                )
                logger.info(f"Created collection {collection_name}")
                return True
            except Exception as e:
                if "already exists" in str(e):
                    logger.info(f"Collection {collection_name} already exists (race condition)")
                    return True
                logger.error(f"Failed to create collection: {str(e)}")
                return False

    def store_embeddings(self, embeddings_file: Path):
        """Store embeddings and metadata in Qdrant"""
        try:
            # Read embeddings file
            logger.info(f"Reading embeddings from {embeddings_file}")
            with open(embeddings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            metadata = data.get('metadata', {})
            embeddings = data.get('embeddings', [])
            
            logger.info(f"Found {len(embeddings)} embeddings to store")
            logger.info(f"Vector size: {metadata.get('vector_size')}")
            
            # Ensure collection exists
            collection_name = "job_embeddings"
            vector_size = metadata.get('vector_size', 768)
            
            if not self.ensure_collection_exists(collection_name, vector_size):
                return {
                    'success': False,
                    'error': "Failed to create/verify collection"
                }
            
            # Prepare points for upload
            points = []
            for job in embeddings:
                point = models.PointStruct(
                    id=job['job_id'],
                    vector=job['embedding'],
                    payload=job['metadata']
                )
                points.append(point)
            
            # Upload in batches
            batch_size = 100
            success_count = 0
            
            for i in range(0, len(points), batch_size):
                batch = points[i:i + batch_size]
                try:
                    self.client.upsert(
                        collection_name=collection_name,
                        points=batch
                    )
                    success_count += len(batch)
                    logger.info(f"Uploaded batch of {len(batch)} points to Qdrant ({i+1}-{i+len(batch)} of {len(points)})")
                except Exception as e:
                    logger.error(f"Error uploading batch: {str(e)}")
            
            logger.info(f"\n=== Upload Summary ===")
            logger.info(f"Total embeddings processed: {len(embeddings)}")
            logger.info(f"Successfully uploaded: {success_count}")
            logger.info(f"Failed to upload: {len(embeddings) - success_count}")
            
            return {
                'success': True,
                'total_embeddings': len(embeddings),
                'uploaded_embeddings': success_count,
                'failed_embeddings': len(embeddings) - success_count
            }
            
        except Exception as e:
            logger.error(f"Error storing embeddings: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e)
            }

    def test_search(self, query: str, limit: int = 5):
        """Test search functionality"""
        try:
            # Search in Qdrant
            collection_name = "job_embeddings"
            results = self.client.search(
                collection_name=collection_name,
                query_vector=[0.0] * 768,  # Placeholder vector - in real app, generate from query
                limit=limit
            )
            
            # Print results
            logger.info(f"\n=== Search Results for: {query} ===")
            for hit in results:
                logger.info(f"Score: {hit.score:.4f}")
                logger.info(f"Title: {hit.payload.get('title')}")
                logger.info(f"URL: {hit.payload.get('url')}")
                logger.info("---")
            
        except Exception as e:
            logger.error(f"Error testing search: {str(e)}")

if __name__ == "__main__":
    # Get the latest embeddings file
    embeddings_dir = Path('database/embeddings')
    embeddings_files = sorted(embeddings_dir.glob('job_embeddings_*.json'), key=lambda x: x.stat().st_mtime, reverse=True)
    
    if not embeddings_files:
        logger.error("No embeddings files found")
    else:
        latest_file = embeddings_files[0]
        logger.info(f"Using latest embeddings file: {latest_file}")
        
        # Store embeddings in Qdrant
        store = QdrantStore()
        result = store.store_embeddings(latest_file)
        
        if result['success']:
            # Test search
            store.test_search("machine learning engineer", limit=3)
            store.test_search("software developer", limit=3)
            store.test_search("product manager", limit=3)