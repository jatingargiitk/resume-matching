import os
import json
import logging
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import google.generativeai as genai
from pypdf import PdfReader
from qdrant_client import QdrantClient, models

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize Gemini
gemini_api_key = os.getenv('GEMINI_API_KEY')
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY must be set in environment variables")
genai.configure(api_key=gemini_api_key)

# Initialize Qdrant
qdrant_url = os.getenv('QDRANT_URL')
qdrant_api_key = os.getenv('QDRANT_API_KEY')
if not qdrant_url or not qdrant_api_key:
    raise ValueError("QDRANT_URL and QDRANT_API_KEY must be set in environment variables")

qdrant_client = QdrantClient(
    url=qdrant_url,
    api_key=qdrant_api_key,
    prefer_grpc=True
)

# Configure upload settings
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {str(e)}")
        raise

def generate_embedding(text: str) -> list:
    """Generate embedding using Gemini API"""
    try:
        result = genai.embed_content(
            model="models/embedding-001",
            content=text,
            task_type="retrieval_document"
        )
        
        # Get embedding and normalize
        embedding = result['embedding']
        return embedding
    except Exception as e:
        logger.error(f"Error generating embedding: {str(e)}")
        raise

def find_matching_jobs(resume_embedding: list, limit: int = 5) -> list:
    """Find matching jobs using Qdrant"""
    try:
        results = qdrant_client.search(
            collection_name="job_embeddings",
            query_vector=resume_embedding,
            limit=limit
        )
        
        matches = []
        for hit in results:
            match = {
                'score': float(hit.score),  # Convert score to float for JSON serialization
                'title': hit.payload.get('title'),
                'url': hit.payload.get('url'),
                'description': hit.payload.get('description')
            }
            matches.append(match)
        
        return matches
    except Exception as e:
        logger.error(f"Error searching jobs: {str(e)}")
        raise

def analyze_resume_with_gemini(resume_text: str, job_matches: list) -> Dict[str, Any]:
    """Analyze resume and job matches using Gemini"""
    try:
        model = genai.GenerativeModel('gemini-2.5-pro')
        
        prompt = f"""
        You are an ethical AI career advisor with expertise in resume analysis and job matching. Your role is to provide objective, skill-based analysis while avoiding any form of discrimination.

        Guidelines:
        1. Focus ONLY on skills, qualifications, and experience
        2. DO NOT consider or mention any personal characteristics like:
           - Age, gender, race, ethnicity
           - Names or personal identifiers
           - Location or nationality
           - Educational institution names (focus on degree/qualification only)
           - Photos or visual elements
        3. Base match scores purely on:
           - Technical skills match
           - Experience level match
           - Industry knowledge match
           - Required qualifications match
        4. For skill gaps:
           - Focus on specific technical or professional skills
           - Avoid personal judgments
           - Suggest only job-relevant skills
        5. Provide clear, objective reasoning for each match

        Resume:
        {resume_text}

        Matching Jobs:
        {json.dumps(job_matches, indent=2)}

        Analyze each job match and provide:
        1. A match score (0-100) based ONLY on concrete skills and qualifications and experience
        2. List of matching skills found in both resume and job requirements
        3. List of specific technical or professional skills needed for the role that are not evident in the resume
        4. A brief, objective explanation focusing on skill alignment

        Format your response as a JSON object with this structure:
        {{
            "matches": [
                {{
                    "job_title": "title",
                    "match_score": 85,
                    "matching_skills": ["skill1", "skill2"],
                    "skill_gaps": ["missing1", "missing2"],
                    "explanation": "Brief explanation"
                }}
            ]
        }}

        Remember: Focus solely on professional qualifications and maintain complete objectivity in your analysis.
        """
        
        response = model.generate_content(prompt)
        
        # Clean up response to ensure valid JSON
        response_text = response.text
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        
        analysis = json.loads(response_text)
        return analysis
    except Exception as e:
        logger.error(f"Error analyzing resume: {str(e)}")
        raise

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """Handle resume upload and processing"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only PDF files are allowed'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)
        logger.info(f"Saved file: {file_path}")
        
        try:
            # Extract text from PDF
            resume_text = extract_text_from_pdf(file_path)
            logger.info(f"Extracted {len(resume_text)} characters from PDF")
            
            # Generate embedding
            resume_embedding = generate_embedding(resume_text)
            logger.info(f"Generated embedding of size {len(resume_embedding)}")
            
            # Find matching jobs
            matches = find_matching_jobs(resume_embedding)
            logger.info(f"Found {len(matches)} matching jobs")
            
            # Analyze matches
            analysis = analyze_resume_with_gemini(resume_text, matches)
            logger.info("Completed resume analysis")
            
            # Clean up
            os.remove(file_path)
            
            return jsonify({
                'success': True,
                'matches': analysis['matches']
            })
            
        finally:
            # Ensure file is cleaned up even if processing fails
            if os.path.exists(file_path):
                os.remove(file_path)
    
    except Exception as e:
        logger.error(f"Error processing resume: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)