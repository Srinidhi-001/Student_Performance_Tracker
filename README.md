# Student Performance Tracker - Python User Guide

This directory contains a **100% working, production-grade Python & Flask application** that allows teachers to register student names, record scores for different subjects, compute student GPA averages, and view advanced classroom statistics.

The application contains two distinct interfaces:
1. **Command Line Interface (CLI):** A menu-driven terminal tool featuring scanner inputs, robust data validation, and real-time outputs.
2. **Web-Based Interface:** A modern, fully responsive web application powered by **Flask** with database persistence on **SQLite**.

---

## 📂 Project Directory Structure

Your Python project consists of the following key files:
```text
student_tracker/
├── student_records.db     # Automatically created SQLite database
├── tracker.py             # Main OOP implementation & Console CLI Tool
├── app.py                 # Flask Server & Route Controller
├── requirements.txt       # Dependencies manifest for pip/deployment
├── Procfile               # Heroku production deployment instructions
└── templates/             # HTML Templates for the Flask Web Interface
    ├── index.html         # Teacher Directory & Grade Assignment page
    └── student_details.html # Individual student visual report card
```

---

## ⚡ Quick Start: Prerequisites & Local Setup

### 1. Create a Virtual Environment (Recommended)
Isolate your dependencies by running:
```bash
# On macOS / Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies
Install all package requirements listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## 🖥️ Running the Console Interface (`tracker.py`)

Run the main command-line application:
```bash
python tracker.py
```

### CLI Terminal Menu Options
Upon launching, you will see a console menu with the following choices:
```text
🎓  STUDENT PERFORMANCE TRACKER MENU  🎓
=============================================
 1. Add Student (Name & Roll Number)
 2. Add / Edit Grades (Math, Science, etc.)
 3. View Student Profile Details
 4. Calculate Student Average Grade
 5. View Subject Statistics (Class Avg & Topper)
 6. Save Data Locally (Backup JSON)
 7. Exit Tracker
=============================================
Enter your choice (1-7):
```

### Interaction Examples

#### Option 1: Adding a Student
- **Prompt:** `Enter Student Name:`
- **Input:** `Alice Johnson`
- **Prompt:** `Enter Unique Roll Number:`
- **Input:** `S101`
- **Output:** `✅ Student 'Alice Johnson' (Roll No: S101) added successfully.`
- *Validation Check: Entering `S101` again will output: `❌ Error: A student with Roll Number 'S101' already exists.`*

#### Option 2: Adding Grades
- **Prompt:** `Enter Student Roll Number:`
- **Input:** `S101`
- **Prompt:** `Enter Subject (e.g., Math, Science, English):`
- **Input:** `Math`
- **Prompt:** `Enter Grade (0-100):`
- **Input:** `94.5`
- **Output:** `✅ Grade 94.5 assigned to Alice Johnson for subject 'Math'.`
- *Validation Check: Entering a score of `-5` or `105` will output: `❌ Error: Grade must be between 0 and 100.`*

#### Option 5: Viewing Subject Statistics
- **Prompt:** `Enter Subject to analyze:`
- **Input:** `Math`
- **Output:**
  ```text
  📈 Statistics for 'Math':
   - Class Average Grade: 87.25%
   - Top Performing Student: Alice Johnson (Roll: S101) with score 94.5
  ```

---

## 🌐 Running the Web Application (`app.py`)

Run the local web-based server:
```bash
python app.py
```
After executing, navigate to: **`http://localhost:5000`** in your browser.

- Use the **Add Student Form** to insert new student entries.
- Use the **Assign/Edit Grades Form** to record class scores.
- Select **Report Card** next to any student inside the directory table to open an elegant, responsive visual dashboard showing customized score progress meters.
- Click **Save & Export Backup** to generate a local JSON file backup and see a raw payload printout.

---

## 🚀 Cloud Deployment Guide (Heroku)

To make your web application live, follow these standard steps to deploy it on Heroku:

### Step 1: Install Heroku CLI & Log In
```bash
heroku login
```

### Step 2: Initialize Git Repository
In your project folder (`student_tracker/`), run:
```bash
git init
git add .
git commit -m "Initial commit of Student Performance Tracker"
```

### Step 3: Create Heroku Application
```bash
heroku create my-student-tracker-app
```

### Step 4: Deploy your Code
Push your code using Git, which prompts Heroku to read your `requirements.txt` and execute the startup script inside the `Procfile`:
```bash
git push heroku main
```

### Step 5: Open Deployed Link
Verify the live app:
```bash
heroku open
```
The application will be accessible globally, with your SQLite database storing records persistently inside the cloud container!
