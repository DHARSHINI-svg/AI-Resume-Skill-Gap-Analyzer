from flask import Flask, render_template, request
import PyPDF2
import spacy
from skills import job_skills, courses

app = Flask(__name__)
nlp = spacy.load("en_core_web_sm")

def extract_text(pdf_file):
    reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text.lower()

def extract_skills(text):
    found = []
    for skill in sum(job_skills.values(), []):
        if skill in text and skill not in found:
            found.append(skill)
    return found

def skill_score(found, role):
    total = len(set(job_skills[role]))
    return int((len(found) / total) * 100)

def recommend_courses(missing):
    rec = {}
    for skill in missing:
        if skill in courses:
            rec[skill] = courses[skill]
    return rec

def resume_feedback(score):
    if score >= 80:
        return "Excellent resume match for this job role."
    elif score >= 50:
        return "Good resume, but skill improvement is recommended."
    else:
        return "Low match. Add more job-specific skills to your resume."

@app.route("/", methods=["GET", "POST"])
def index():
    found = []
    missing = []
    score = 0
    feedback = ""
    recommendations = {}

    if request.method == "POST":
        pdf = request.files["resume"]
        role = request.form["role"]

        text = extract_text(pdf)
        found = extract_skills(text)
        missing = list(set(job_skills[role]) - set(found))

        score = skill_score(found, role)
        feedback = resume_feedback(score)
        recommendations = recommend_courses(missing)

    return render_template(
        "index.html",
        found=found,
        missing=missing,
        score=score,
        feedback=feedback,
        recommendations=recommendations
    )

if __name__ == "__main__":
    app.run(debug=True)
