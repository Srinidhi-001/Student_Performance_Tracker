import sqlite3
import json
import os

class Student:
    """
    Represents a student with a name, roll number, and a dictionary of grades.
    """
    def __init__(self, name, rollnumber, grades=None):
        self.name = name
        self.rollnumber = rollnumber
        # grades format: {"Math": 85, "Science": 90}
        self.grades = grades if grades is not None else {}

    def add_grade(self, subject, grade):
        """Adds or updates a grade for a specific subject."""
        if 0 <= grade <= 100:
            self.grades[subject] = grade
            return True
        return False

    def calculate_average(self):
        """Calculates the average grade of the student across all subjects."""
        if not self.grades:
            return 0.0
        return sum(self.grades.values()) / len(self.grades)

    def display_info(self):
        """Returns a string summary of the student's details."""
        avg = self.calculate_average()
        grades_str = ", ".join([f"{sub}: {grd}" for sub, grd in self.grades.items()])
        if not grades_str:
            grades_str = "No grades recorded yet."
        return (f"Roll Number: {self.rollnumber}\n"
                f"Name: {self.name}\n"
                f"Grades: {grades_str}\n"
                f"Average Grade: {avg:.2f}")


class StudentTracker:
    """
    Manages a collection of students, persistent storage using SQLite,
    and performs analytics like class average and subject toppers.
    """
    def __init__(self, db_name="student_records.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name)
        self.create_tables()

    def create_tables(self):
        """Initializes the database tables if they do not exist."""
        cursor = self.conn.cursor()
        # Create students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                rollnumber TEXT PRIMARY KEY,
                name TEXT NOT NULL
            )
        ''')
        # Create grades table (composite key ensures one grade per subject per student)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS grades (
                rollnumber TEXT,
                subject TEXT,
                grade REAL,
                PRIMARY KEY (rollnumber, subject),
                FOREIGN KEY (rollnumber) REFERENCES students(rollnumber) ON DELETE CASCADE
            )
        ''')
        self.conn.commit()

    def add_student(self, name, rollnumber):
        """Adds a student to the database. Validates roll number uniqueness."""
        name = name.strip()
        rollnumber = rollnumber.strip()
        
        if not name or not rollnumber:
            print("❌ Error: Name and Roll Number cannot be empty.")
            return False

        cursor = self.conn.cursor()
        try:
            cursor.execute("INSERT INTO students (rollnumber, name) VALUES (?, ?)", (rollnumber, name))
            self.conn.commit()
            print(f"✅ Student '{name}' (Roll No: {rollnumber}) added successfully.")
            return True
        except sqlite3.IntegrityError:
            print(f"❌ Error: A student with Roll Number '{rollnumber}' already exists.")
            return False

    def add_grade(self, rollnumber, subject, grade):
        """Assigns a grade for a subject. Validates the grade is between 0 and 100."""
        rollnumber = rollnumber.strip()
        subject = subject.strip()

        if not rollnumber or not subject:
            print("❌ Error: Roll Number and Subject cannot be empty.")
            return False

        if not (0 <= grade <= 100):
            print("❌ Error: Grade must be between 0 and 100.")
            return False

        # Verify student exists
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM students WHERE rollnumber = ?", (rollnumber,))
        student = cursor.fetchone()
        if not student:
            print(f"❌ Error: Student with Roll Number '{rollnumber}' not found.")
            return False

        try:
            # Insert or replace grade for student + subject
            cursor.execute('''
                INSERT INTO grades (rollnumber, subject, grade) 
                VALUES (?, ?, ?)
                ON CONFLICT(rollnumber, subject) DO UPDATE SET grade = excluded.grade
            ''', (rollnumber, subject, grade))
            self.conn.commit()
            print(f"✅ Grade {grade} assigned to {student[0]} for subject '{subject}'.")
            return True
        except sqlite3.Error as e:
            print(f"❌ Database Error: {e}")
            return False

    def get_student(self, rollnumber):
        """Retrieves a Student object from the database containing all grades."""
        rollnumber = rollnumber.strip()
        cursor = self.conn.cursor()
        
        # Get student basic info
        cursor.execute("SELECT name FROM students WHERE rollnumber = ?", (rollnumber,))
        student_row = cursor.fetchone()
        if not student_row:
            return None

        # Get student grades
        cursor.execute("SELECT subject, grade FROM grades WHERE rollnumber = ?", (rollnumber,))
        grades_rows = cursor.fetchall()
        
        grades_dict = {row[0]: row[1] for row in grades_rows}
        return Student(student_row[0], rollnumber, grades_dict)

    def view_student_details(self, rollnumber):
        """Displays details of a single student including all subjects and average."""
        student = self.get_student(rollnumber)
        if not student:
            print(f"❌ Student with Roll Number '{rollnumber}' not found.")
            return False
        
        print("\n" + "="*40)
        print("          STUDENT PROFILE CARD          ")
        print("="*40)
        print(student.display_info())
        print("="*40 + "\n")
        return True

    def calculate_average(self, rollnumber):
        """Returns the average grade for a specific student."""
        student = self.get_student(rollnumber)
        if not student:
            print(f"❌ Student with Roll Number '{rollnumber}' not found.")
            return None
        return student.calculate_average()

    def get_all_students(self):
        """Returns list of all Student objects."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT rollnumber, name FROM students")
        students_rows = cursor.fetchall()
        
        students_list = []
        for roll, name in students_rows:
            # Load grades for this student
            cursor.execute("SELECT subject, grade FROM grades WHERE rollnumber = ?", (roll,))
            grades = {row[0]: row[1] for row in cursor.fetchall()}
            students_list.append(Student(name, roll, grades))
        return students_list

    def get_class_average(self, subject):
        """Calculates class average score for a specific subject."""
        subject = subject.strip()
        cursor = self.conn.cursor()
        cursor.execute("SELECT AVG(grade) FROM grades WHERE LOWER(subject) = LOWER(?)", (subject,))
        row = cursor.fetchone()
        if row and row[0] is not None:
            return row[0]
        return None

    def get_subject_topper(self, subject):
        """Finds the top-performing student in a particular subject."""
        subject = subject.strip()
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.name, s.rollnumber, g.grade 
            FROM grades g
            JOIN students s ON g.rollnumber = s.rollnumber
            WHERE LOWER(g.subject) = LOWER(?)
            ORDER BY g.grade DESC LIMIT 1
        ''', (subject,))
        row = cursor.fetchone()
        if row:
            return {"name": row[0], "rollnumber": row[1], "grade": row[2]}
        return None

    def save_data_locally(self, filepath="backup_data.json"):
        """Exports all student records and grades to a JSON backup file."""
        students = self.get_all_students()
        data = []
        for s in students:
            data.append({
                "name": s.name,
                "rollnumber": s.rollnumber,
                "grades": s.grades
            })
        
        try:
            with open(filepath, "w") as f:
                json.dump(data, f, indent=4)
            print(f"💾 Backup successfully saved locally to '{filepath}'.")
            return True
        except Exception as e:
            print(f"❌ Error saving backup: {e}")
            return False

    def close(self):
        """Closes the SQLite database connection."""
        self.conn.close()


def print_menu():
    print("\n" + "🎓" + "  STUDENT PERFORMANCE TRACKER MENU  " + "🎓")
    print("="*45)
    print(" 1. Add Student (Name & Roll Number)")
    print(" 2. Add / Edit Grades (Math, Science, English, etc.)")
    print(" 3. View Student Profile Details")
    print(" 4. Calculate Student Average Grade")
    print(" 5. View Subject Statistics (Class Avg & Topper)")
    print(" 6. Save Data Locally (Backup JSON)")
    print(" 7. Exit Tracker")
    print("="*45)


def main():
    tracker = StudentTracker()
    
    print("\nWelcome to the Student Performance Tracker CLI Application!")
    print("Data is being persistently saved to SQLite ('student_records.db').")

    while True:
        print_menu()
        choice = input("Enter your choice (1-7): ").strip()
        
        if choice == "1":
            print("\n--- Add Student ---")
            name = input("Enter Student Name: ")
            rollnumber = input("Enter Unique Roll Number: ")
            tracker.add_student(name, rollnumber)

        elif choice == "2":
            print("\n--- Add Grades ---")
            rollnumber = input("Enter Student Roll Number: ")
            # Verify student exists before bothering for more inputs
            student = tracker.get_student(rollnumber)
            if not student:
                print(f"❌ Error: Student with Roll Number '{rollnumber}' not found.")
                continue
                
            subject = input("Enter Subject (e.g., Math, Science, English): ")
            
            try:
                grade_input = input("Enter Grade (0-100): ")
                grade = float(grade_input)
                tracker.add_grade(rollnumber, subject, grade)
            except ValueError:
                print("❌ Error: Grade must be a numerical value.")

        elif choice == "3":
            print("\n--- View Student Details ---")
            rollnumber = input("Enter Student Roll Number: ")
            tracker.view_student_details(rollnumber)

        elif choice == "4":
            print("\n--- Calculate Student Average ---")
            rollnumber = input("Enter Student Roll Number: ")
            student = tracker.get_student(rollnumber)
            if student:
                avg = student.calculate_average()
                print(f"📊 Student {student.name}'s average grade is: {avg:.2f}")
            else:
                print(f"❌ Student with Roll Number '{rollnumber}' not found.")

        elif choice == "5":
            print("\n--- View Subject Statistics ---")
            subject = input("Enter Subject to analyze: ")
            avg = tracker.get_class_average(subject)
            topper = tracker.get_subject_topper(subject)
            
            if avg is not None:
                print(f"\n📈 Statistics for '{subject}':")
                print(f" - Class Average Grade: {avg:.2f}")
                if topper:
                    print(f" - Top Performing Student: {topper['name']} (Roll: {topper['rollnumber']}) with score {topper['grade']:.1f}")
            else:
                print(f"ℹ️ No grades recorded yet for subject '{subject}'.")

        elif choice == "6":
            print("\n--- Save Data Locally ---")
            filepath = input("Enter backup filename (default: backup_data.json): ").strip()
            if not filepath:
                filepath = "backup_data.json"
            tracker.save_data_locally(filepath)

        elif choice == "7":
            print("\nThank you for using the Student Performance Tracker! Goodbye! 👋")
            tracker.close()
            break
        else:
            print("❌ Invalid Choice! Please enter a number from 1 to 7.")

if __name__ == "__main__":
    main()
