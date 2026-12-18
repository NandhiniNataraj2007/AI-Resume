
from flask import Flask, render_template, request
from pypdf import PdfReader
from docx import Document
from io import BytesIO
import re

app = Flask(__name__)

SKILLS = [
    "python", "java", "html", "css",
    "javascript", "sql", "mysql",
    "flask", "django", "react",
    "machine learning", "data analysis",
    "communication", "teamwork"
]

def extract_resume(file):
    data = file.read()
    name = file.filename.lower()

    if name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        return " ".join(page.extract_text() or "" for page in reader.pages)

    elif name.endswith(".docx"):
        doc = Document(BytesIO(data))
        return " ".join(p.text for p in doc.paragraphs)

    elif name.endswith(".txt"):
        return data.decode("utf-8", errors="ignore")

    return ""

def find_skills(text):
    text = text.lower()
    return [
        skill for skill in SKILLS
        if re.search(r"(?<![a-z0-9+#])" + re.escape(skill) + r"(?![a-z0-9+#])", text)
    ]

@app.route("/", methods=["GET", "POST"])
def home():

    result = None
    error = None

    if request.method == "POST":

        resume = request.files.get("resume")
        job = request.form.get("job_description", "")

        if not resume or not resume.filename:
            error = "Please upload a resume."

        else:
            text = extract_resume(resume)

            if not text.strip():
                error = "Unable to read resume."

            else:
                resume_skills = find_skills(text)
                job_skills = find_skills(job)

                matched = [
                    s for s in job_skills if s in resume_skills
                ]

                missing = [
                    s for s in job_skills if s not in resume_skills
                ]

                score = round(
                    len(matched) / len(job_skills) * 100
                ) if job_skills else 0

                result = {
                    "score": score,
                    "matched": matched,
                    "missing": missing
                }

    return render_template(
        "index.html",
        result=result,
        error=error
    )

if __name__ == "__main__":
    app.run(port=5000)
