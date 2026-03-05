from flask import Flask, render_template, request, redirect, jsonify
import json
import os
from datetime import datetime, date

app = Flask(__name__)

DATA_FILE = "data.json"
TARGET_HOURS = 40


# ---------- LOAD DATA ----------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"study_logs": [], "exams": []}

    with open(DATA_FILE, "r") as f:
        return json.load(f)


# ---------- SAVE DATA ----------
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


# ---------- DASHBOARD ----------
@app.route("/")
def dashboard():

    data = load_data()

    progress_dict = {}

    for log in data["study_logs"]:
        subject = log["subject"]
        hours = log["hours"]

        if subject not in progress_dict:
            progress_dict[subject] = 0

        progress_dict[subject] += hours

    progress = list(progress_dict.items())

    total_hours = sum(progress_dict.values())

    if total_hours == 0:
        productivity = 0
    else:
        productivity = min(int((total_hours / TARGET_HOURS) * 100), 100)

    today = date.today()
    exams = []

    for exam in data["exams"]:

        exam_date = datetime.strptime(exam["exam_date"], "%Y-%m-%d").date()

        days_left = (exam_date - today).days

        exams.append((exam["subject"], days_left))

    return render_template(
        "dashboard.html",
        progress=progress,
        productivity=productivity,
        exams=exams
    )


# ---------- ADD STUDY ----------
@app.route("/add", methods=["POST"])
def add():

    subject = request.form["subject"]
    hours = int(request.form["hours"])

    data = load_data()

    data["study_logs"].append({
        "subject": subject,
        "hours": hours,
        "date": str(date.today())
    })

    save_data(data)

    return redirect("/")


# ---------- ADD EXAM ----------
@app.route("/add_exam", methods=["POST"])
def add_exam():

    subject = request.form["subject"]
    exam_date = request.form["exam_date"]

    data = load_data()

    data["exams"].append({
        "subject": subject,
        "exam_date": exam_date
    })

    save_data(data)

    return redirect("/")


# ---------- AI STUDY CHATBOT ----------
@app.route("/chat", methods=["POST"])
def chat():

    message = request.json["message"].lower()

    data = load_data()

    # ---------- EXAM QUESTIONS ----------
    if "exam" in message or "test" in message:

        if not data["exams"]:
            reply = "You haven't added any exams yet."

        else:

            today = date.today()

            exam_list = []

            for exam in data["exams"]:

                exam_date = datetime.strptime(
                    exam["exam_date"], "%Y-%m-%d").date()

                days_left = (exam_date - today).days

                exam_list.append(
                    f"{exam['subject']} exam in {days_left} days"
                )

            reply = "Upcoming exams:\n" + "\n".join(exam_list)

    # ---------- TIMETABLE ----------
    elif "timetable" in message or "schedule" in message:

        reply = """
Recommended Study Plan:

Morning (6–8 AM)
Learn new topics

Afternoon (2–4 PM)
Practice problems

Evening (7–8 PM)
Revision

Night (9–9:30 PM)
Quick recap
"""

    # ---------- PRODUCTIVITY ----------
    elif "productivity" in message or "efficient" in message:

        reply = """
Tips to improve study efficiency:

• Study in 45 minute sessions  
• Take short breaks  
• Avoid phone distractions  
• Revise daily  
• Sleep 7–8 hours
"""

    # ---------- STUDY HOURS ----------
    elif "how many hours" in message:

        reply = "4–6 focused hours per day is enough if you study consistently."

    # ---------- MOTIVATION ----------
    elif "motivate" in message or "motivation" in message:

        reply = "Believe in yourself. Small daily progress leads to big success."

    # ---------- PROGRAMMING QUESTIONS ----------
    elif "python" in message:

        reply = "Python is a simple programming language widely used in AI, automation, and web development."

    elif "java" in message:

        reply = "Java is an object-oriented programming language that uses classes and objects."

    elif "data structure" in message:

        reply = "Data structures organize data efficiently. Examples include arrays, stacks, queues, and trees."

    # ---------- GREETING ----------
    elif "hi" in message or "hello" in message:

        reply = "Hello! I am your AI Study Buddy. Ask me about exams, study tips, or programming."

    # ---------- DEFAULT ----------
    else:

        reply = "I can help with exams, study schedules, productivity tips, and programming doubts."

    return jsonify({"reply": reply})


# ---------- RUN APP ----------
if __name__ == "__main__":
    app.run(debug=True)