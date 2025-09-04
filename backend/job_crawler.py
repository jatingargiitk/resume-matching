from firecrawl import Firecrawl
import os
import json
import logging
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def serialize_document(doc):
    """Helper function to serialize Firecrawl Document objects"""
    try:
        return {
            'markdown': doc.markdown if hasattr(doc, 'markdown') else None,
            'metadata': {
                'title': doc.metadata.title if hasattr(doc.metadata, 'title') else None,
                'description': doc.metadata.description if hasattr(doc.metadata, 'description') else None,
                'language': doc.metadata.language if hasattr(doc.metadata, 'language') else None,
                'sourceURL': doc.metadata.sourceURL if hasattr(doc.metadata, 'sourceURL') else None,
                'url': doc.metadata.url if hasattr(doc.metadata, 'url') else None,
                'statusCode': doc.metadata.statusCode if hasattr(doc.metadata, 'statusCode') else None,
                'contentType': doc.metadata.contentType if hasattr(doc.metadata, 'contentType') else None,
                # Add any other metadata fields you want to capture
            },
            'html': doc.html if hasattr(doc, 'html') else None
        }
    except Exception as e:
        logger.error(f"Error serializing document: {str(e)}")
        return {
            'error': 'Failed to serialize document',
            'error_details': str(e)
        }

def extract_job_details(doc):
    """Extract structured job information from a document"""
    try:
        # Extract from metadata
        title = doc.metadata.title.replace(' @ Ema', '') if hasattr(doc.metadata, 'title') else ''
        description = doc.metadata.description if hasattr(doc.metadata, 'description') else ''
        url = doc.metadata.sourceURL if hasattr(doc.metadata, 'sourceURL') else ''
        
        # Parse markdown content for additional details
        content = doc.markdown if hasattr(doc, 'markdown') else ''
        
        # Extract location, type, and department from content
        location = None
        employment_type = None
        department = None
        
        content_lines = content.split('\n')
        for line in content_lines:
            if '## Location' in line:
                location = next((l.strip() for l in content_lines[content_lines.index(line)+1:] if l.strip()), None)
            elif '## Employment Type' in line:
                employment_type = next((l.strip() for l in content_lines[content_lines.index(line)+1:] if l.strip()), None)
            elif '## Department' in line:
                department = next((l.strip() for l in content_lines[content_lines.index(line)+1:] if l.strip()), None)

        return {
            'title': title,
            'description': description,
            'url': url,
            'location': location,
            'employment_type': employment_type,
            'department': department,
            'content': content,
        }
    except Exception as e:
        logger.error(f"Error extracting job details: {str(e)}")
        return None

class JobCrawler:
    def __init__(self):
        self.api_key = os.getenv('FIRECRAWL_API_KEY')
        if not self.api_key:
            raise ValueError("FIRECRAWL_API_KEY environment variable not set")
            
        self.firecrawl = Firecrawl(api_key=self.api_key)
        
        # Create database directory if it doesn't exist
        self.db_dir = Path('database')
        self.db_dir.mkdir(exist_ok=True)
        
        # Create jobs directory inside database
        self.jobs_dir = self.db_dir / 'jobs'
        self.jobs_dir.mkdir(exist_ok=True)

    def crawl_jobs(self, url: str = 'https://jobs.ashbyhq.com/ema'):
        """
        Crawl job listings and store them in the database directory
        """
        try:
            logger.info(f"Starting to crawl jobs from: {url}")
            
            # Define the schema for job data
            job_schema = {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "requirements": {"type": "string"},
                    "location": {"type": "string"},
                    "department": {"type": "string"},
                    "employmentType": {"type": "string"}
                }
            }

            # Crawl with specific options for job listings
            response = self.firecrawl.crawl(
                url=url,
                limit=100,  # Adjust based on expected number of job listings
                scrape_options={
                    'formats': [
                        'markdown',
                        {'type': 'json', 'schema': job_schema}
                    ],
                    'proxy': 'auto',
                    'maxAge': 600000,
                    'onlyMainContent': True
                }
            )

            # Create timestamp for this crawl
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Serialize and save raw crawl data
            raw_data = [serialize_document(doc) for doc in response.data]
            raw_data_path = self.jobs_dir / f'raw_jobs_{timestamp}.json'
            with open(raw_data_path, 'w', encoding='utf-8') as f:
                json.dump(raw_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Raw job data saved to: {raw_data_path}")
            
            # Process and save individual job listings
            processed_jobs = []
            for doc in response.data:
                try:
                    job_data = extract_job_details(doc)
                    if job_data:
                        job_data['crawled_at'] = timestamp
                        processed_jobs.append(job_data)
                        logger.info(f"Processed job: {job_data.get('title', 'Unknown Title')}")
                except Exception as e:
                    logger.error(f"Error processing job item: {str(e)}")
                    continue
            
            # Save processed jobs
            processed_data_path = self.jobs_dir / f'processed_jobs_{timestamp}.json'
            with open(processed_data_path, 'w', encoding='utf-8') as f:
                json.dump(processed_jobs, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Processed {len(processed_jobs)} jobs")
            logger.info(f"Processed job data saved to: {processed_data_path}")
            
            return {
                'success': True,
                'jobs_count': len(processed_jobs),
                'raw_data_path': str(raw_data_path),
                'processed_data_path': str(processed_data_path)
            }

        except Exception as e:
            logger.error(f"Error crawling jobs: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                'success': False,
                'error': str(e)
            }

if __name__ == "__main__":
    # Test the crawler
    try:
        crawler = JobCrawler()
        result = crawler.crawl_jobs()
        print(result)
    except ValueError as e:
        print(f"Error: {str(e)}")
        print("Please make sure to set the FIRECRAWL_API_KEY in your .env file")