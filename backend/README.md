# Resume Matching Backend

A Flask-based backend service that uses AI to match resumes with job descriptions. The service leverages Google's Gemini API for text analysis and embeddings, and Qdrant for vector similarity search.

## Features

- PDF resume parsing and text extraction
- Job description crawling and processing
- AI-powered resume analysis using Google Gemini
- Vector similarity search using Qdrant
- Ethical and unbiased matching algorithm
- RESTful API endpoints

## Prerequisites

- Python 3.8+
- pip
- Virtual environment (recommended)
- Access to Google Gemini API
- Access to Qdrant vector database
- Firecrawl API key (for job crawling)

## Environment Setup

1. Create a `.env` file in the backend directory with the following variables:
```
GEMINI_API_KEY=your_gemini_api_key
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
FIRECRAWL_API_KEY=your_firecrawl_api_key
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Project Structure

```
backend/
├── app.py                      # Main Flask application
├── job_crawler.py             # Job description crawler
├── process_unique_jobs.py     # Job data deduplication
├── job_embeddings.py         # Generate embeddings for jobs
├── store_embeddings_qdrant.py # Store embeddings in Qdrant
├── requirements.txt          # Python dependencies
├── uploads/                  # Temporary storage for uploads
└── database/                 # Storage for crawled data
    ├── jobs/                # Raw and processed job data
    └── embeddings/          # Job embeddings
```

## API Endpoints

### POST /api/upload-resume
Upload and analyze a resume against stored job descriptions.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: 
  - file: PDF file (required)

**Response:**
```json
{
    "success": true,
    "matches": [
        {
            "job_title": "string",
            "match_score": number,
            "matching_skills": ["string"],
            "skill_gaps": ["string"],
            "explanation": "string"
        }
    ]
}
```

## Job Data Pipeline

1. **Crawl Jobs**: 
```bash
python job_crawler.py
```
Crawls job listings and saves raw data to `database/jobs/raw_jobs_[timestamp].json`

2. **Process Unique Jobs**:
```bash
python process_unique_jobs.py
```
Deduplicates job data and saves to `database/jobs/unique_jobs_[timestamp].json`

3. **Generate Embeddings**:
```bash
python job_embeddings.py
```
Creates embeddings for job descriptions using Gemini API

4. **Store in Qdrant**:
```bash
python store_embeddings_qdrant.py
```
Stores job embeddings in Qdrant for similarity search

## Running the Server

Start the Flask development server:
```bash
python app.py
```
The server will start on `http://localhost:5000`

## Ethical Considerations

The matching algorithm is designed to be:
- Unbiased and non-discriminatory
- Focused solely on skills and qualifications
- Transparent in its decision-making process
- Compliant with fair hiring practices

## Error Handling

The API implements comprehensive error handling for:
- Invalid file types
- Missing files
- PDF parsing errors
- API failures
- Database connection issues

## Logging

Detailed logging is implemented throughout the application for:
- File uploads and processing
- API interactions
- Database operations
- Error tracking

## Security

- API keys are managed through environment variables
- File uploads are sanitized and validated
- Temporary files are automatically cleaned up
- CORS is configured for frontend integration