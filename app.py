import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from tracker import StudentTracker, Student

app = Flask(__name__)
app.secret_key = "secret_student_tracker_key"

# Database path
DB_PATH = "student_records.db"

def get_tracker():
    """Helper to return a fresh tracker instance connected to the DB."""
    return StudentTracker(DB_PATH)

@app.route("/")
def index():
    tracker = get_tracker()
    students = tracker.get_all_students()
    
    # Calculate some summary stats for the dashboard
    total_students = len(students)
    
    # Get distinct subjects to display statistical summaries
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT subject FROM grades")
    subjects = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    subject_stats = []
    for sub in subjects:
        avg = tracker.get_class_average(sub)
        topper = tracker.get_subject_topper(sub)
        subject_stats.append({
            "subject": sub,
            "average": round(avg, 2) if avg is not None else None,
            "topper_name": topper["name"] if topper else "N/A",
            "topper_grade": topper["grade"] if topper else "N/A"
        })
    
    tracker.close()
    return render_template("index.html", students=students, total_students=total_students, subject_stats=subject_stats)

@app.route("/student/add", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    rollnumber = request.form.get("rollnumber", "").strip()
    
    if not name or not rollnumber:
        flash("❌ Name and Roll Number cannot be empty!", "error")
        return redirect(url_for("index"))
    
    tracker = get_tracker()
    # Check uniqueness
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM students WHERE rollnumber = ?", (rollnumber,))
    exists = cursor.fetchone()
    conn.close()
    
    if exists:
        flash(f"❌ Roll Number '{rollnumber}' already exists for student '{exists[0]}'.", "error")
        tracker.close()
        return redirect(url_for("index"))
        
    success = tracker.add_student(name, rollnumber)
    tracker.close()
    
    if success:
        flash(f"✅ Student '{name}' added successfully!", "success")
    else:
        flash("❌ Failed to add student. Please check input parameters.", "error")
        
    return redirect(url_for("index"))

@app.route("/grade/add", methods=["POST"])
def add_grade():
    rollnumber = request.form.get("rollnumber", "").strip()
    subject = request.form.get("subject", "").strip()
    grade_val = request.form.get("grade", "").strip()
    
    if not rollnumber or not subject or not grade_val:
        flash("❌ All fields are required to add/edit grades!", "error")
        return redirect(url_for("index"))
        
    try:
        grade = float(grade_val)
        if not (0 <= grade <= 100):
            flash("❌ Grade must be between 0 and 100!", "error")
            return redirect(url_for("index"))
    except ValueError:
        flash("❌ Grade must be a numerical value!", "error")
        return redirect(url_for("index"))
        
    tracker = get_tracker()
    success = tracker.add_grade(rollnumber, subject, grade)
    tracker.close()
    
    if success:
        flash(f"✅ Grade successfully updated for student!", "success")
    else:
        flash(f"❌ Failed to assign grade. Ensure Roll Number exists.", "error")
        
    return redirect(url_for("index"))

@app.route("/student/<rollnumber>")
def view_student(rollnumber):
    tracker = get_tracker()
    student = tracker.get_student(rollnumber)
    tracker.close()
    
    if not student:
        flash(f"❌ Student with Roll Number '{rollnumber}' not found.", "error")
        return redirect(url_for("index"))
        
    return render_template("student_details.html", student=student)

@app.route("/backup")
def backup_data():
    tracker = get_tracker()
    # Save locally
    tracker.save_data_locally("backup_data.json")
    
    # Also return it as a JSON download
    students = tracker.get_all_students()
    data = []
    for s in students:
        data.append({
            "name": s.name,
            "rollnumber": s.rollnumber,
            "grades": s.grades
        })
    tracker.close()
    return jsonify(data)

if __name__ == "__main__":
    # Standard Flask listener
    app.run(host="0.0.0.0", port=5000, debug=True)
