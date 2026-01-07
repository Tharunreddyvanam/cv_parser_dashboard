from flask import Flask, render_template, request, redirect, session
import os

from database import init_db, get_db_connection
from parser.text_extractor import extract_text
from parser.entity_extractor import extract_name, extract_email, extract_phone
from parser.skills_extractor import extract_skills
from parser.experience_extractor import extract_experience
from parser.education_extractor import extract_education

app = Flask(__name__)
app.secret_key = "secret_key"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

init_db()

# ---------------- ROOT ----------------
@app.route("/")
def home():
    return redirect("/login")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["role"] = "admin"
            return redirect("/upload-jd")
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

def logged_in():
    return "role" in session

# ---------------- UPLOAD + JD ----------------
@app.route("/upload-jd", methods=["GET", "POST"])
def upload_jd():
    if not logged_in():
        return redirect("/login")

    result = None

    if request.method == "POST":
        resume = request.files["resume"]
        jd_text = request.form["jd"]

        resume_path = os.path.join(UPLOAD_FOLDER, resume.filename)
        resume.save(resume_path)

        text = extract_text(resume_path)

        resume_skills = set(extract_skills(text))
        jd_skills = set(extract_skills(jd_text))
        matched_skills = resume_skills & jd_skills

        match = int((len(matched_skills) / len(jd_skills)) * 100) if jd_skills else 0

        experience = extract_experience(text)
        education = extract_education(text)

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO candidates
            (name, email, phone, experience, education, skills, resume_file)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            extract_name(text),
            extract_email(text),
            extract_phone(text),
            experience,
            education,
            ", ".join(resume_skills),
            resume.filename
        ))
        conn.commit()
        conn.close()

        result = {
            "match": match,
            "experience": experience,
            "education": education,

            "resume_skill_count": len(resume_skills),
            "jd_skill_count": len(jd_skills),
            "matched_skill_count": len(matched_skills),

            "matched_skills": sorted(list(matched_skills)),
            "missing_skills": sorted(list(jd_skills - resume_skills)),
            "extra_skills": sorted(list(resume_skills - jd_skills))
        }

    return render_template("upload_jd.html", result=result)

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if not logged_in():
        return redirect("/login")

    conn = get_db_connection()
    candidates = conn.execute(
        "SELECT * FROM candidates WHERE is_deleted = 0"
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", candidates=candidates)

# ---------------- ARCHIVE ----------------
@app.route("/archive")
def archive():
    if not logged_in():
        return redirect("/login")

    conn = get_db_connection()
    archived = conn.execute(
        "SELECT * FROM candidates WHERE is_deleted = 1"
    ).fetchall()
    conn.close()

    return render_template("archive.html", candidates=archived)

# ---------------- SOFT DELETE ----------------
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = get_db_connection()
    conn.execute("UPDATE candidates SET is_deleted = 1 WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")

# ---------------- RESTORE ----------------
@app.route("/restore/<int:id>", methods=["POST"])
def restore(id):
    conn = get_db_connection()
    conn.execute("UPDATE candidates SET is_deleted = 0 WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/archive")

# ---------------- HARD DELETE ----------------
@app.route("/delete-permanent/<int:id>", methods=["POST"])
def delete_permanent(id):
    conn = get_db_connection()
    row = conn.execute(
        "SELECT resume_file FROM candidates WHERE id = ?", (id,)
    ).fetchone()

    if row and row["resume_file"]:
        file_path = os.path.join(UPLOAD_FOLDER, row["resume_file"])
        if os.path.exists(file_path):
            os.remove(file_path)

    conn.execute("DELETE FROM candidates WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/archive")

if __name__ == "__main__":
    app.run(debug=True)
