import os
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
import google.generativeai as genai
import numpy as np

# Load environment variables
load_dotenv()

# Configure logging with more detailed format
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class JobEmbeddings:
    def __init__(self):
        # Initialize Gemini
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not gemini_api_key:
            raise ValueError("GEMINI_API_KEY must be set in environment variables")
        
        # Initialize Gemini
        genai.configure(api_key=gemini_api_key)
        logger.info("Initialized Gemini API with provided key")
        
        # Set up paths
        self.db_dir = Path('database')
        self.jobs_dir = self.db_dir / 'jobs'
        self.embeddings_dir = self.db_dir / 'embeddings'
        self.embeddings_dir.mkdir(exist_ok=True)
        logger.info(f"Set up directories: {self.embeddings_dir}")

        # Embedding model configuration
        self.model = "models/embedding-001"
        self.vector_size = 768
        logger.info(f"Using model: {self.model} with vector size: {self.vector_size}")

    async def generate_embedding(self, content: str) -> List[float]:
        """Generate embeddings using Gemini API"""
        try:
            logger.info("Generating embedding for content length: %d chars", len(content))
            
            # Generate embedding using the model
            result = genai.embed_content(
                model=self.model,
                content=content,
                task_type="retrieval_document"
            )
            logger.info("Received embedding response from Gemini API")
            
            # Log the result structure for debugging
            logger.debug(f"Raw response: {result}")
            
            # Get the embedding values from the result
            # The API returns {'embedding': [...]} directly
            embedding = result['embedding']
            logger.info(f"Got embedding vector of size: {len(embedding)}")
            
            # Convert to numpy array and normalize
            embedding_array = np.array(embedding)
            normalized = embedding_array / np.linalg.norm(embedding_array)
            logger.info("Normalized embedding vector successfully")
            
            # Verify normalization
            norm = np.linalg.norm(normalized)
            logger.info(f"Normalized vector magnitude: {norm:.6f} (should be close to 1.0)")
            
            return normalized.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            logger.error(f"Result structure: {result}")  # Log the result structure
            raise

    async def generate_and_save_embeddings(self, jobs_file: Path):
        """Generate embeddings for jobs and save them locally"""
        try:
            # Read jobs file
            with open(jobs_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                jobs = data.get('jobs', [])

            logger.info(f"Processing {len(jobs)} jobs from {jobs_file}")
            
            # Process jobs and store embeddings
            job_embeddings = []
            success_count = 0
            error_count = 0
            
            for i, job in enumerate(jobs, 1):
                try:
                    logger.info(f"\nProcessing job {i}/{len(jobs)}: {job.get('title', 'Unknown')}")
                    
                    # Generate embedding for content
                    content = job.get('content', '')
                    logger.info(f"Content length: {len(content)} chars")
                    
                    embedding = await self.generate_embedding(content)
                    logger.info(f"Successfully generated embedding of size {len(embedding)}")
                    
                    # Store job data with embedding
                    job_with_embedding = {
                        "job_id": abs(hash(job.get('url', ''))),
                        "embedding": embedding,
                        "metadata": {  # Store metadata separately for Qdrant payload
                            "title": job.get('title', ''),
                            "url": job.get('url', ''),
                            "description": job.get('description', ''),
                            "crawled_at": job.get('crawled_at', '')
                        }
                    }
                    job_embeddings.append(job_with_embedding)
                    success_count += 1
                    logger.info(f"Successfully processed job: {job.get('title', 'Unknown')}")
                    
                    if i % 10 == 0:  # Log progress every 10 jobs
                        logger.info(f"=== Progress: {i}/{len(jobs)} jobs processed ===")
                        logger.info(f"Successful: {success_count}, Failed: {error_count}")
                    
                except Exception as e:
                    error_count += 1
                    logger.error(f"Error processing job {job.get('title', 'Unknown')}: {str(e)}")
                    continue
            
            # Save embeddings to file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            embeddings_file = self.embeddings_dir / f'job_embeddings_{timestamp}.json'
            
            with open(embeddings_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'metadata': {
                        'model': self.model,
                        'vector_size': self.vector_size,
                        'total_jobs': len(jobs),
                        'successful_embeddings': success_count,
                        'failed_embeddings': error_count,
                        'source_file': str(jobs_file),
                        'processed_at': datetime.now().isoformat()
                    },
                    'embeddings': job_embeddings
                }, f, indent=2)
            
            logger.info(f"\n=== Final Results ===")
            logger.info(f"Total jobs processed: {len(jobs)}")
            logger.info(f"Successful embeddings: {success_count}")
            logger.info(f"Failed embeddings: {error_count}")
            logger.info(f"Saved embeddings to: {embeddings_file}")
            
            return {
                'success': True,
                'embeddings_file': str(embeddings_file),
                'total_jobs': len(jobs),
                'successful_embeddings': success_count,
                'failed_embeddings': error_count
            }

        except Exception as e:
            logger.error(f"Error processing jobs file: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e)
            }

if __name__ == "__main__":
    import asyncio
    
    async def main():
        try:
            embedder = JobEmbeddings()
            
            # Process the specified unique jobs file
            unique_jobs_file = Path('database/jobs/unique_jobs_20250902_172545.json')
            if not unique_jobs_file.exists():
                raise FileNotFoundError(f"Unique jobs file not found: {unique_jobs_file}")
            
            # Generate and save embeddings
            result = await embedder.generate_and_save_embeddings(unique_jobs_file)
            print("\nProcessing result:", json.dumps(result, indent=2))
            
        except ValueError as e:
            print(f"Error: {str(e)}")
            print("Please make sure to set the required environment variables")

    asyncio.run(main())