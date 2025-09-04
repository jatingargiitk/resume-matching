import json
import logging
from pathlib import Path
from datetime import datetime
from collections import OrderedDict
from typing import Dict, Any, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def process_raw_jobs(raw_jobs_file: Path) -> None:
    """Process raw jobs file and save only unique jobs"""
    try:
        # Read raw jobs file
        logger.info(f"Reading raw jobs file: {raw_jobs_file}")
        with open(raw_jobs_file, 'r', encoding='utf-8') as f:
            raw_jobs = json.load(f)
        
        # Process jobs and remove duplicates using URL as key
        unique_jobs = OrderedDict()  # Use OrderedDict to maintain order
        duplicates_count = 0
        application_urls_skipped = 0
        
        for item in raw_jobs:
            metadata = item.get('metadata', {})
            url = metadata.get('url')
            
            if not url:
                logger.warning(f"Job with title '{metadata.get('title', 'Unknown')}' has no URL, skipping")
                continue
            
            # Skip application URLs
            if url.endswith('/application'):
                application_urls_skipped += 1
                continue
                
            if url not in unique_jobs:
                # Create job entry
                job = {
                    'title': metadata.get('title', '').replace(' @ Ema', '').strip(),
                    'url': url,
                    'description': metadata.get('description', ''),
                    'content': item.get('markdown', ''),
                    'language': metadata.get('language', ''),
                    'crawled_at': datetime.now().isoformat()
                }
                unique_jobs[url] = job
            else:
                duplicates_count += 1
                logger.info(f"Found duplicate job with URL: {url}")
        
        unique_jobs_list = list(unique_jobs.values())
        logger.info(f"Found {len(unique_jobs_list)} unique jobs")
        logger.info(f"Removed {duplicates_count} duplicates")
        logger.info(f"Skipped {application_urls_skipped} application URLs")
        
        # Save unique jobs to new file
        output_dir = raw_jobs_file.parent
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = output_dir / f'unique_jobs_{timestamp}.json'
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'metadata': {
                    'original_count': len(raw_jobs),
                    'unique_count': len(unique_jobs_list),
                    'duplicates_removed': duplicates_count,
                    'application_urls_skipped': application_urls_skipped,
                    'processed_at': datetime.now().isoformat(),
                    'source_file': str(raw_jobs_file)
                },
                'jobs': unique_jobs_list
            }, f, indent=2)
        
        logger.info(f"Saved unique jobs to: {output_file}")
        
    except Exception as e:
        logger.error(f"Error processing raw jobs: {str(e)}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    # Get the latest raw jobs file
    db_dir = Path('database/jobs')
    raw_jobs_files = sorted(db_dir.glob('raw_jobs_*.json'), key=lambda x: x.stat().st_mtime, reverse=True)
    
    if not raw_jobs_files:
        logger.error("No raw jobs files found")
    else:
        latest_file = raw_jobs_files[0]
        logger.info(f"Processing latest raw jobs file: {latest_file}")
        process_raw_jobs(latest_file)