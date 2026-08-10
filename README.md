# 🎓 Student Performance Tracker

A Python and Flask-based **Student Performance Tracker** that allows teachers or users to manage student records, assign subject grades, calculate performance statistics, and view student report cards through a web interface.

The project provides both a **Command-Line Interface (CLI)** and a **Web-Based Interface** using Flask and SQLite.

---

## 📌 Project Overview

The Student Performance Tracker is designed to simplify the process of maintaining and analyzing student academic records.

The application allows users to:

- Add new students
- Store student names and roll numbers
- Add and edit subject grades
- Calculate student average scores
- View subject-wise class statistics
- Identify top-performing students
- View individual student report cards
- Store student information using SQLite
- Export/backup student data
- Access the system through a web browser
- Manage student records through a command-line interface

---

## ✨ Features

### 👨‍🎓 Student Management

- Add new students
- Store unique roll numbers
- View registered students
- Prevent duplicate student records
- View individual student details

### 📊 Performance Management

- Add subject grades
- Edit existing grades
- Validate scores between 0 and 100
- Calculate student average performance
- Display subject-wise statistics
- Identify top-performing students

### 🌐 Web Application

The Flask web interface provides:

- Responsive student dashboard
- Student registration
- Grade assignment
- Student report cards
- Performance visualization
- SQLite database integration

### 💻 Command-Line Interface

The project also includes a menu-driven CLI application for managing student records directly from the terminal.

### 💾 Database

The application uses **SQLite** for local data storage.

---

# 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Flask | Web application framework |
| SQLite | Database |
| HTML5 | Web page structure |
| CSS3 | Web page styling |
| Jinja2 | Flask template rendering |
| Git | Version control |
| GitHub | Source code hosting |

---

# 📂 Project Structure

```text
Student_Perfomance_Tracker/
│
├── .gitignore
├── README.md
├── Procfile
├── app.py
├── tracker.py
├── requirements.txt
│
└── templates/
    ├── index.html
    └── student_details.html