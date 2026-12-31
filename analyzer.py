import os, re, json
import pdfplumber
from groq import Groq

def extract_resume_text(pdf_file):
    """Extract readable text from an uploaded PDF."""
    pages_text = []
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            pages_text.append(page.extract_text() or "")
    return "\n".join(pages_text)

def clean_words(text):
    return set(re.findall(r"[a-zA-Z][a-zA-Z+#.-]{1,}", text.lower()))

def calculate_ats_score(resume_text, job_description, role):
    """Simple keyword overlap score; this is an estimate, not a real ATS verdict."""
    if job_description.strip():
        source = job_description
    else:
        source = role + " skills: python, communication, problem solving, teamwork, sql, excel, projects, education"
    stop = {"the","and","for","with","you","your","are","this","that","from","will","our","have","has","using","into","job","role"}
    keywords = [w for w in clean_words(source) if w not in stop and len(w) > 2]
    resume_words = clean_words(resume_text)
    matched = sorted([w for w in keywords if w in resume_words])
    missing = sorted([w for w in keywords if w not in resume_words])
    score = round((len(matched) / len(keywords)) * 100) if keywords else 0
    return min(score, 100), matched[:50], missing[:50]

def analyze_with_ai(resume_text, role, job_description):
    """Use Groq when an API key exists; otherwise return a useful local analysis."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return {
            "resume_score": 60,
            "summary": "Basic analysis completed. Add GROQ_API_KEY in .env for detailed AI feedback.",
            "strengths": ["Resume PDF text was successfully extracted."],
            "weaknesses": ["AI review is not enabled yet."],
            "suggestions": ["Add measurable achievements.", "Tailor skills to the job description.", "Use clear section headings."]
        }

    client = Groq(api_key=api_key)
    prompt = f"""
You are a helpful resume reviewer. Review the resume for the role: {role}.
Job description: {job_description[:5000]}
Resume text: {resume_text[:12000]}

Return ONLY valid JSON with these keys:
resume_score (integer 0-100), summary (string), strengths (array of strings),
weaknesses (array of strings), suggestions (array of strings).
Be honest, practical, and do not invent qualifications.
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    return json.loads(response.choices[0].message.content)
def improve_resume_with_ai(resume_text, job_role):

    prompt = f"""
    You are a professional resume writer.

    Improve the following resume for the job role: {job_role}

    Resume:
    {resume_text}

    Instructions:
    1. Improve grammar and professional language.
    2. Make sentences stronger.
    3. Highlight relevant skills.
    4. Improve work experience descriptions.
    5. Use professional resume format.
    6. Do not invent qualifications or experience.
    7. Keep all information truthful.

    Return the improved resume content.
    """

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3
        )

        return completion.choices[0].message.content

    except Exception as e:
        return f"Error improving resume: {e}"
