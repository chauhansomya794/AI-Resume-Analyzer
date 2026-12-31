# AI Resume Analyzer

## Features
- Upload and read text-based PDF resumes
- Estimate ATS keyword overlap against a job description
- Optional AI feedback through Groq
- SQLite analysis history and dashboard
- Downloadable PDF report

## Setup (Windows)
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal in VS Code.
4. Create environment (optional but recommended):
   `py -m venv .venv`
5. Activate it:
   `.venv\\Scripts\\activate`
6. Install packages:
   `python -m pip install -r requirements.txt`
7. Copy `.env.example` to `.env` and paste your Groq API key after `GROQ_API_KEY=`.
8. Run:
   `python -m streamlit run app.py`

## Notes
- ATS score here is a basic keyword-overlap estimate, not a score from a commercial ATS.
- Scanned/image-only PDFs need OCR, which is not included.
- Keep your `.env` private. Never upload it to GitHub.
