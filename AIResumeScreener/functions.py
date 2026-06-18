import os
import json
import PyPDF2
import docx
from openai import OpenAI
from django.conf import settings


# ─────────────────────────────────────────────
#  PDF / DOCX text extraction
# ─────────────────────────────────────────────

def extract_text_from_pdf(file_path):
    """Extract plain text from a PDF file."""
    try:
        text = ""
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text.strip()
    except Exception as e:
        raise Exception(f"PDF extraction error: {str(e)}")


def extract_text_from_docx(file_path):
    """Extract plain text from a Word (.docx) file."""
    try:
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        raise Exception(f"DOCX extraction error: {str(e)}")


def extract_resume_text(file_path):
    """Auto-detect file type and extract text."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext in ['.docx', '.doc']:
        return extract_text_from_docx(file_path)
    else:
        raise Exception(f"Unsupported file type: {ext}. Please upload PDF or DOCX.")


# ─────────────────────────────────────────────
#  OpenAI GPT-4 Analysis
# ─────────────────────────────────────────────

def analyze_resume_with_ai(resume_text, job_description):
    """
    Send resume text + job description to GPT-4.
    Returns structured JSON with match score, skills, suggestions.
    """
    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt = f"""
You are an expert HR recruiter and resume screening specialist.

Analyze the following resume against the job description and provide a detailed evaluation.

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}

Return ONLY a valid JSON object with this exact structure:
{{
    "match_score": <integer 0-100>,
    "candidate_summary": "<2-3 sentence summary of the candidate>",
    "matched_skills": ["skill1", "skill2", "..."],
    "missing_skills": ["skill1", "skill2", "..."],
    "experience_match": "<Excellent / Good / Average / Poor>",
    "strengths": ["strength1", "strength2", "..."],
    "weaknesses": ["weakness1", "weakness2", "..."],
    "recommendation": "<Shortlist / Consider / Reject>",
    "recommendation_reason": "<brief reason for recommendation>"
}}

Scoring guide:
- 80-100: Excellent match, strongly shortlist
- 60-79: Good match, worth considering
- 40-59: Average match, review carefully
- 0-39: Poor match, likely reject

Return ONLY the JSON, no extra text.
"""

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert HR recruiter. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000
        )

        raw_response = response.choices[0].message.content.strip()

        # Clean up in case GPT adds markdown fences
        if raw_response.startswith("```"):
            raw_response = raw_response.strip("```json").strip("```").strip()

        analysis = json.loads(raw_response)
        return analysis

    except json.JSONDecodeError as e:
        raise Exception(f"AI response parsing error: {str(e)}")
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")


# ─────────────────────────────────────────────
#  Main screening function
# ─────────────────────────────────────────────

def screen_resume(screening_obj):
    """
    Full pipeline:
    1. Extract text from uploaded resume file
    2. Send to GPT-4 for analysis
    3. Return analysis dict
    """
    file_path = screening_obj.resume_file.path
    job_desc = screening_obj.job_description

    if not job_desc:
        raise Exception("Job description is required for screening.")

    # Step 1: Extract text
    resume_text = extract_resume_text(file_path)

    if not resume_text or len(resume_text.strip()) < 50:
        raise Exception("Could not extract meaningful text from the resume. Please check the file.")

    # Step 2: AI analysis
    analysis = analyze_resume_with_ai(resume_text, job_desc)

    return resume_text, analysis
