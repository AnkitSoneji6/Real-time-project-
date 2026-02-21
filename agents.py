import google.generativeai as genai
import json
import time

class QuotaExceededError(Exception):
    """Custom exception for Gemini API 429 Quota Exceeded."""
    pass

def configure_gemini(api_key):
    genai.configure(api_key=api_key)

def _call_gemini(prompt, model_name="gemini-1.5-flash", max_retries=3):
    """Helper method to call Gemini and handle basic retries and quota errors."""
    model = genai.GenerativeModel(model_name)
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            error_msg = str(e).lower()
            if "quota" in error_msg or "429" in error_msg:
                raise QuotaExceededError("Gemini API Quota Exceeded")
            
            if attempt == max_retries - 1:
                raise e
            time.sleep(2)

def parse_resume(resume_text):
    """Extracts role, skills, and experience_level from a resume text using Gemini."""
    prompt = f"""
    You are an expert technical recruiter. Analyze the following resume text.
    Extract the candidate's primary role, top 3-5 core skills, and experience level.
    Return ONLY a valid JSON object strictly matching this schema:
    {{
        "role": "extracted primary role",
        "skills": ["skill1", "skill2"],
        "experience_level": "e.g., Entry-level, Mid-level, Senior"
    }}
    
    Resume Text:
    {resume_text}
    """
    try:
        response_text = _call_gemini(prompt)
        # Attempt to clean potential markdown formatting
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
            
        return json.loads(response_text.strip())
    except QuotaExceededError:
        return {"error": "Quota Exceeded", "role": "Unknown", "skills": [], "experience_level": "Unknown"}
    except Exception as e:
        return {"error": str(e), "role": "Unknown", "skills": [], "experience_level": "Unknown"}

def discover_jobs(role, location):
    """Generates a list of mock job opportunities for the given role and location."""
    prompt = f"""
    Generate 3 realistic, mock tech job opportunities for a '{role}' located in or willing to work remotely from '{location}'.
    Return ONLY a valid JSON array of objects strictly matching this schema:
    [
        {{
            "company": "Company Name",
            "role": "Job Title",
            "location": "Location or Remote",
            "email": "hr@company.com"
        }}
    ]
    """
    try:
        response_text = _call_gemini(prompt)
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        elif response_text.startswith("```"):
            response_text = response_text[3:-3]
            
        return json.loads(response_text.strip())
    except QuotaExceededError:
        # Graceful degradation via static structured fallback
        return [
            {"company": "TechNova Dynamics", "role": role, "location": location, "email": "careers@technovadynamics.mock"},
            {"company": "DataSphere Labs", "role": role, "location": "Remote", "email": "jobs@dataspherelabs.mock"},
            {"company": "CloudForge Systems", "role": role, "location": location, "email": "hr@cloudforgesystems.mock"}
        ]
    except Exception:
        return []

def generate_cover_letter(skills, company, role):
    """Generates a hyper-personalized cover letter."""
    prompt = f"""
    Write a brief, punchy, and highly personalized cover letter tailored for the {role} position at {company}.
    Highlight these core skills logically: {', '.join(skills)}.
    Do NOT include placeholder brackets like [Your Name] in the signature. End it gracefully.
    Keep it under 150 words.
    """
    try:
        return _call_gemini(prompt)
    except QuotaExceededError:
        # Fallback Template Engine
        return f"Dear Hiring Team at {company},\n\nI am writing to express my strong interest in the {role} position. With my background and well-honed skills in {', '.join(skills)}, I am confident in my ability to contribute effectively and immediately to your dynamic team.\n\nPlease find my resume attached for your review. I look forward to the opportunity to discuss how my experience perfectly aligns with your current technical needs.\n\nBest regards,\n[Candidate]"

def generate_interview_questions(role):
    """Generates tailored interview preparation questions based on the role."""
    prompt = f"""
    Generate 10 highly tailored, challenging tactical and behavioral interview questions for a {role} position.
    Format as a numbered markdown list.
    """
    try:
        return _call_gemini(prompt)
    except QuotaExceededError:
        return "1. Tell me about a time you faced a significant technical challenge.\n2. How do you approach debugging complex systems without clear logs?\n3. Describe a time you had to learn a new framework quickly.\n*(Fallback limits reached - displaying partial mock questions)*"
