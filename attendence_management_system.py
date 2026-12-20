
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


# ==========================================
# DATABASE MANAGEMENT
# ==========================================

class DatabaseManager:

    def __init__(self):
        self.conn = sqlite3.connect("attendance.db")
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT UNIQUE NOT NULL,
                department TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date DATE NOT NULL,
                status TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        """)

        self.conn.commit()

    # Add new student
    def add_student(self, name, roll_number, department):
        try:
            cursor = self.conn.cursor()

            cursor.execute(
                "INSERT INTO students (name, roll_number, department) VALUES (?, ?, ?)",
                (name, roll_number, department)
            )

            self.conn.commit()
            return True

        except sqlite3.IntegrityError:
            return False

    # Mark attendance
    def mark_attendance(self, roll_number, status):
        cursor = self.conn.cursor()
        today = datetime.now().date()

        cursor.execute(
            "SELECT id FROM students WHERE roll_number = ?",
            (roll_number,)
        )

        result = cursor.fetchone()

        if result:
            student_id = result[0]

            cursor.execute(
                """SELECT id FROM attendance
                   WHERE student_id = ? AND date = ?""",
                (student_id, today)
            )

            existing = cursor.fetchone()

            if existing:
                cursor.execute(
                    "UPDATE attendance SET status = ? WHERE id = ?",
                    (status, existing[0])
                )
            else:
                cursor.execute(
                    """INSERT INTO attendance
                       (student_id, date, status)
                       VALUES (?, ?, ?)""",
                    (student_id, today, status)
                )

            self.conn.commit()
            return True

        return False

    # Get all students
    def get_students(self):
        cursor = self.conn.cursor()

        cursor.execute(
            "SELECT id, name, roll_number, department FROM students"
        )

        return cursor.fetchall()

    # Get attendance records
    def get_attendance(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT students.name,
                   students.roll_number,
                   attendance.date,
                   attendance.status
            FROM attendance
            JOIN students
            ON students.id = attendance.student_id
            ORDER BY attendance.date DESC
        """)

        return cursor.fetchall()

    # Calculate attendance percentage
    def calculate_percentage(self, roll_number):
        cursor = self.conn.cursor()

        cursor.execute(
            "SELECT id FROM students WHERE roll_number = ?",
            (roll_number,)
        )

        result = cursor.fetchone()

        if not result:
            return None

        student_id = result[0]

        cursor.execute("""
            SELECT COUNT(*),
                   SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END)
            FROM attendance
            WHERE student_id = ?
        """, (student_id,))

        total, present = cursor.fetchone()

        if total == 0:
            return 0

        return (present or 0) / total * 100

    # Close database
    def close(self):
        self.conn.close()


# ==========================================
# ATTENDANCE MANAGEMENT GUI
# ==========================================

class AttendanceSystem:

    def __init__(self, root):

        self.root = root
        self.root.title("Student Attendance Management System")
        self.root.geometry("950x650")
        self.root.configure(bg="#eef2f7")

        self.db = DatabaseManager()

        self.setup_gui()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    # ======================================
    # GUI DESIGN
    # ======================================

    def setup_gui(self):

        title = tk.Label(
            self.root,
            text="STUDENT ATTENDANCE MANAGEMENT SYSTEM",
            font=("Arial", 19, "bold"),
            bg="#243b55",
            fg="white",
            pady=15
        )

        title.pack(fill="x")

        # Main frame
        main_frame = tk.Frame(
            self.root,
            bg="#eef2f7",
            padx=20,
            pady=15
        )

        main_frame.pack(fill="both", expand=True)

        # Student registration section
        student_frame = tk.LabelFrame(
            main_frame,
            text="Add New Student",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )

        student_frame.pack(fill="x", pady=10)

        tk.Label(
            student_frame,
            text="Student Name:",
            bg="white"
        ).grid(row=0, column=0, padx=5, pady=8)

        self.name_entry = tk.Entry(student_frame, width=20)
        self.name_entry.grid(row=0, column=1, padx=5)

        tk.Label(
            student_frame,
            text="Roll Number:",
            bg="white"
        ).grid(row=0, column=2, padx=5)

        self.roll_entry = tk.Entry(student_frame, width=20)
        self.roll_entry.grid(row=0, column=3, padx=5)

        tk.Label(
            student_frame,
            text="Department:",
            bg="white"
        ).grid(row=1, column=0, padx=5, pady=8)

        self.dept_entry = tk.Entry(student_frame, width=20)
        self.dept_entry.grid(row=1, column=1, padx=5)

        tk.Button(
            student_frame,
            text="Add Student",
            command=self.add_student,
            bg="#2874a6",
            fg="white",
            padx=15
        ).grid(row=1, column=3, pady=8)

        # Attendance section
        attendance_frame = tk.LabelFrame(
            main_frame,
            text="Mark Attendance",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )

        attendance_frame.pack(fill="x", pady=10)

        tk.Label(
            attendance_frame,
            text="Roll Number:",
            bg="white"
        ).grid(row=0, column=0, padx=5)

        self.attendance_roll = tk.Entry(
            attendance_frame,
            width=20
        )

        self.attendance_roll.grid(
            row=0, column=1, padx=5
        )

        self.status_var = tk.StringVar(value="Present")

        tk.Radiobutton(
            attendance_frame,
            text="Present",
            variable=self.status_var,
            value="Present",
            bg="white"
        ).grid(row=0, column=2, padx=10)

        tk.Radiobutton(
            attendance_frame,
            text="Absent",
            variable=self.status_var,
            value="Absent",
            bg="white"
        ).grid(row=0, column=3, padx=10)

        tk.Button(
            attendance_frame,
            text="Mark Attendance",
            command=self.mark_attendance,
            bg="#239b56",
            fg="white",
            padx=15
        ).grid(row=1, column=1, pady=12)

        # Percentage section
        percentage_frame = tk.LabelFrame(
            main_frame,
            text="Attendance Percentage",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=12
        )

        percentage_frame.pack(fill="x", pady=10)

        tk.Label(
            percentage_frame,
            text="Enter Roll Number:",
            bg="white"
        ).pack(side="left", padx=10)

        self.percentage_entry = tk.Entry(
            percentage_frame,
            width=20
        )

        self.percentage_entry.pack(side="left", padx=10)

        tk.Button(
            percentage_frame,
            text="Calculate Percentage",
            command=self.show_percentage,
            bg="#8e44ad",
            fg="white"
        ).pack(side="left", padx=10)

        self.percentage_label = tk.Label(
            percentage_frame,
            text="Attendance: --",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#243b55"
        )

        self.percentage_label.pack(side="left", padx=15)

        # Records section
        records_frame = tk.LabelFrame(
            main_frame,
            text="Attendance Records",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )

        records_frame.pack(fill="both", expand=True, pady=10)

        columns = (
            "Name",
            "Roll Number",
            "Date",
            "Status"
        )

        self.tree = ttk.Treeview(
            records_frame,
            columns=columns,
            show="headings",
            height=8
        )

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=170, anchor="center")

        self.tree.pack(
            fill="both",
            expand=True
        )

        # Buttons
        button_frame = tk.Frame(
            main_frame,
            bg="#eef2f7"
        )

        button_frame.pack(pady=8)

        tk.Button(
            button_frame,
            text="View Students",
            command=self.view_students,
            bg="#34495e",
            fg="white",
            width=18
        ).pack(side="left", padx=8)

        tk.Button(
            button_frame,
            text="Refresh Records",
            command=self.refresh_records,
            bg="#16a085",
            fg="white",
            width=18
        ).pack(side="left", padx=8)

        tk.Button(
            button_frame,
            text="Clear Fields",
            command=self.clear_fields,
            bg="#c0392b",
            fg="white",
            width=18
        ).pack(side="left", padx=8)

    # ======================================
    # ADD STUDENT FUNCTION
    # ======================================

    def add_student(self):

        name = self.name_entry.get().strip()
        roll = self.roll_entry.get().strip()
        dept = self.dept_entry.get().strip()

        if not name or not roll or not dept:
            messagebox.showwarning(
                "Warning",
                "Please fill all student details!"
            )
            return

        if self.db.add_student(name, roll, dept):

            messagebox.showinfo(
                "Success",
                "Student added successfully!"
            )

            self.clear_fields()

        else:

            messagebox.showerror(
                "Error",
                "Roll number already exists!"
            )

    # ======================================
    # MARK ATTENDANCE FUNCTION
    # ======================================

    def mark_attendance(self):

        roll = self.attendance_roll.get().strip()
        status = self.status_var.get()

        if not roll:
            messagebox.showwarning(
                "Warning",
                "Please enter roll number!"
            )
            return

        result = self.db.mark_attendance(roll, status)

        if result:

            messagebox.showinfo(
                "Success",
                "Attendance marked successfully!"
            )

            self.attendance_roll.delete(0, tk.END)

            self.refresh_records()

        else:

            messagebox.showerror(
                "Error",
                "Student not found!"
            )

    # ======================================
    # CALCULATE PERCENTAGE
    # ======================================

    def show_percentage(self):

        roll = self.percentage_entry.get().strip()

        if not roll:
            messagebox.showwarning(
                "Warning",
                "Enter roll number!"
            )
            return

        percentage = self.db.calculate_percentage(roll)

        if percentage is None:

            messagebox.showerror(
                "Error",
                "Student not found!"
            )

        else:

            self.percentage_label.config(
                text=f"Attendance: {percentage:.2f}%"
            )

    # ======================================
    # VIEW STUDENTS
    # ======================================

    def view_students(self):

        students = self.db.get_students()

        if not students:
            messagebox.showinfo(
                "Information",
                "No students registered!"
            )
            return

        details = "REGISTERED STUDENTS\n\n"

        for student in students:

            details += (
                f"Name: {student[1]}\n"
                f"Roll Number: {student[2]}\n"
                f"Department: {student[3]}\n"
                "--------------------------\n"
            )

        messagebox.showinfo(
            "Student List",
            details
        )

    # ======================================
    # REFRESH ATTENDANCE RECORDS
    # ======================================

    def refresh_records(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        records = self.db.get_attendance()

        for record in records:

            self.tree.insert(
                "",
                "end",
                values=record
            )

    # ======================================
    # CLEAR INPUT FIELDS
    # ======================================

    def clear_fields(self):

        self.name_entry.delete(0, tk.END)
        self.roll_entry.delete(0, tk.END)
        self.dept_entry.delete(0, tk.END)
        self.attendance_roll.delete(0, tk.END)
        self.percentage_entry.delete(0, tk.END)

        self.percentage_label.config(
            text="Attendance: --"
        )

    # ======================================
    # CLOSE APPLICATION
    # ======================================

    def close_app(self):

        self.db.close()
        self.root.destroy()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AttendanceSystem(root)

    root.mainloop()
    
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


# ==========================================
# DATABASE MANAGEMENT
# ==========================================

class DatabaseManager:

    def __init__(self):
        self.conn = sqlite3.connect("attendance.db")
        self.create_tables()

    def create_tables(self):

        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT UNIQUE NOT NULL,
                department TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date DATE NOT NULL,
                status TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES students(id),
                UNIQUE(student_id, date)
            )
        """)

        self.conn.commit()

    # Add student

    def add_student(self, name, roll_number, department):

        try:

            cursor = self.conn.cursor()

            cursor.execute("""
                INSERT INTO students
                (name, roll_number, department)
                VALUES (?, ?, ?)
            """, (name, roll_number, department))

            self.conn.commit()
            return True

        except sqlite3.IntegrityError:
            return False

    # Mark daily attendance

    def mark_attendance(self, roll_number, status):

        cursor = self.conn.cursor()

        today = datetime.now().date()

        cursor.execute("""
            SELECT id FROM students
            WHERE roll_number = ?
        """, (roll_number,))

        result = cursor.fetchone()

        if result:

            student_id = result[0]

            cursor.execute("""
                SELECT id FROM attendance
                WHERE student_id = ? AND date = ?
            """, (student_id, today))

            existing = cursor.fetchone()

            if existing:

                cursor.execute("""
                    UPDATE attendance
                    SET status = ?,
                        timestamp = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (status, existing[0]))

            else:

                cursor.execute("""
                    INSERT INTO attendance
                    (student_id, date, status)
                    VALUES (?, ?, ?)
                """, (student_id, today, status))

            self.conn.commit()
            return True

        return False

    # Get students

    def get_students(self):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, name, roll_number, department
            FROM students
            ORDER BY name
        """)

        return cursor.fetchall()

    # Get attendance records

    def get_attendance(self):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT
                students.name,
                students.roll_number,
                attendance.date,
                attendance.status
            FROM attendance
            JOIN students
            ON students.id = attendance.student_id
            ORDER BY attendance.date DESC
        """)

        return cursor.fetchall()

    # Calculate attendance

    def calculate_percentage(self, roll_number):

        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id FROM students
            WHERE roll_number = ?
        """, (roll_number,))

        result = cursor.fetchone()

        if not result:
            return None

        student_id = result[0]

        cursor.execute("""
            SELECT
                COUNT(*),
                SUM(
                    CASE
                    WHEN status = 'Present' THEN 1
                    ELSE 0
                    END
                ),
                SUM(
                    CASE
                    WHEN status = 'Absent' THEN 1
                    ELSE 0
                    END
                )
            FROM attendance
            WHERE student_id = ?
        """, (student_id,))

        total, present, absent = cursor.fetchone()

        present = present or 0
        absent = absent or 0

        if total == 0:
            percentage = 0
        else:
            percentage = (present / total) * 100

        return total, present, absent, percentage

    # Close database

    def close(self):
        self.conn.close()


# ==========================================
# ATTENDANCE MANAGEMENT SYSTEM
# ==========================================

class AttendanceSystem:

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Student Attendance Management System"
        )

        self.root.geometry("1000x750")

        self.root.configure(bg="#eef2f7")

        self.db = DatabaseManager()

        self.setup_gui()

        self.refresh_records()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

    # ======================================
    # GUI DESIGN
    # ======================================

    def setup_gui(self):

        title = tk.Label(
            self.root,
            text="STUDENT ATTENDANCE MANAGEMENT SYSTEM",
            font=("Arial", 19, "bold"),
            bg="#243b55",
            fg="white",
            pady=15
        )

        title.pack(fill="x")

        main_frame = tk.Frame(
            self.root,
            bg="#eef2f7",
            padx=20,
            pady=10
        )

        main_frame.pack(fill="both", expand=True)

        # ==================================
        # ADD STUDENT SECTION
        # ==================================

        student_frame = tk.LabelFrame(
            main_frame,
            text="Add New Student",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=12
        )

        student_frame.pack(fill="x", pady=7)

        tk.Label(
            student_frame,
            text="Student Name:",
            bg="white"
        ).grid(row=0, column=0, padx=5, pady=8)

        self.name_entry = tk.Entry(
            student_frame,
            width=20
        )

        self.name_entry.grid(row=0, column=1)

        tk.Label(
            student_frame,
            text="Roll Number:",
            bg="white"
        ).grid(row=0, column=2, padx=5)

        self.roll_entry = tk.Entry(
            student_frame,
            width=20
        )

        self.roll_entry.grid(row=0, column=3)

        tk.Label(
            student_frame,
            text="Department:",
            bg="white"
        ).grid(row=1, column=0, padx=5, pady=8)

        self.dept_entry = tk.Entry(
            student_frame,
            width=20
        )

        self.dept_entry.grid(row=1, column=1)

        tk.Button(
            student_frame,
            text="Add Student",
            command=self.add_student,
            bg="#2874a6",
            fg="white",
            padx=15
        ).grid(row=1, column=3, pady=8)

        # ==================================
        # DAILY ATTENDANCE SECTION
        # ==================================

        attendance_frame = tk.LabelFrame(
            main_frame,
            text="Daily Attendance System",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=12
        )

        attendance_frame.pack(fill="x", pady=7)

        tk.Label(
            attendance_frame,
            text="Roll Number:",
            bg="white"
        ).grid(row=0, column=0, padx=5)

        self.attendance_roll = tk.Entry(
            attendance_frame,
            width=20
        )

        self.attendance_roll.grid(
            row=0, column=1, padx=5
        )

        self.status_var = tk.StringVar(
            value="Present"
        )

        tk.Radiobutton(
            attendance_frame,
            text="Present",
            variable=self.status_var,
            value="Present",
            bg="white"
        ).grid(row=0, column=2, padx=10)

        tk.Radiobutton(
            attendance_frame,
            text="Absent",
            variable=self.status_var,
            value="Absent",
            bg="white"
        ).grid(row=0, column=3, padx=10)

        tk.Button(
            attendance_frame,
            text="Mark Attendance",
            command=self.mark_attendance,
            bg="#239b56",
            fg="white",
            padx=15
        ).grid(row=1, column=1, pady=12)

        # ==================================
        # ATTENDANCE CALCULATOR
        # ==================================

        calculator_frame = tk.LabelFrame(
            main_frame,
            text="Attendance Calculator",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=12
        )

        calculator_frame.pack(fill="x", pady=7)

        tk.Label(
            calculator_frame,
            text="Enter Roll Number:",
            bg="white"
        ).grid(row=0, column=0, padx=5, pady=8)

        self.percentage_entry = tk.Entry(
            calculator_frame,
            width=20
        )

        self.percentage_entry.grid(
            row=0, column=1, padx=5
        )

        tk.Button(
            calculator_frame,
            text="Calculate Attendance",
            command=self.show_percentage,
            bg="#8e44ad",
            fg="white",
            padx=10
        ).grid(row=0, column=2, padx=10)

        self.percentage_label = tk.Label(
            calculator_frame,
            text="Attendance Report will appear here",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#243b55",
            justify="left"
        )

        self.percentage_label.grid(
            row=1,
            column=0,
            columnspan=3,
            pady=12
        )

        # ==================================
        # ATTENDANCE RECORDS
        # ==================================

        records_frame = tk.LabelFrame(
            main_frame,
            text="Daily Attendance Records",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )

        records_frame.pack(
            fill="both",
            expand=True,
            pady=7
        )

        columns = (
            "Name",
            "Roll Number",
            "Date",
            "Status"
        )

        self.tree = ttk.Treeview(
            records_frame,
            columns=columns,
            show="headings",
            height=7
        )

        for col in columns:

            self.tree.heading(
                col,
                text=col
            )

            self.tree.column(
                col,
                width=180,
                anchor="center"
            )

        self.tree.pack(
            fill="both",
            expand=True
        )

        # ==================================
        # BOTTOM BUTTONS
        # ==================================

        button_frame = tk.Frame(
            main_frame,
            bg="#eef2f7"
        )

        button_frame.pack(pady=8)

        tk.Button(
            button_frame,
            text="View Students",
            command=self.view_students,
            bg="#34495e",
            fg="white",
            width=18
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Refresh Records",
            command=self.refresh_records,
            bg="#16a085",
            fg="white",
            width=18
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Clear Fields",
            command=self.clear_fields,
            bg="#c0392b",
            fg="white",
            width=18
        ).pack(side="left", padx=5)

    # ======================================
    # ADD STUDENT
    # ======================================

    def add_student(self):

        name = self.name_entry.get().strip()

        roll = self.roll_entry.get().strip()

        dept = self.dept_entry.get().strip()

        if not name or not roll or not dept:

            messagebox.showwarning(
                "Warning",
                "Please fill all student details!"
            )

            return

        if self.db.add_student(name, roll, dept):

            messagebox.showinfo(
                "Success",
                "Student added successfully!"
            )

            self.clear_fields()

        else:

            messagebox.showerror(
                "Error",
                "Roll number already exists!"
            )

    # ======================================
    # MARK DAILY ATTENDANCE
    # ======================================

    def mark_attendance(self):

        roll = self.attendance_roll.get().strip()

        status = self.status_var.get()

        if not roll:

            messagebox.showwarning(
                "Warning",
                "Please enter roll number!"
            )

            return

        result = self.db.mark_attendance(
            roll,
            status
        )

        if result:

            messagebox.showinfo(
                "Success",
                "Daily attendance saved successfully!"
            )

            self.attendance_roll.delete(
                0, tk.END
            )

            self.refresh_records()

        else:

            messagebox.showerror(
                "Error",
                "Student not found!"
            )

    # ======================================
    # ATTENDANCE CALCULATOR
    # ======================================

    def show_percentage(self):

        roll = self.percentage_entry.get().strip()

        if not roll:

            messagebox.showwarning(
                "Warning",
                "Enter roll number!"
            )

            return

        result = self.db.calculate_percentage(
            roll
        )

        if result is None:

            messagebox.showerror(
                "Error",
                "Student not found!"
            )

            return

        total, present, absent, percentage = result

        if percentage >= 75:

            status = "Eligible - 75% or above"

        else:

            status = "Below 75%"

        report = (
            f"Total Days / Classes: {total}\n"
            f"Present Days: {present}\n"
            f"Absent Days: {absent}\n"
            f"Attendance Percentage: {percentage:.2f}%\n"
            f"Status: {status}"
        )

        self.percentage_label.config(
            text=report
        )

    # ======================================
    # VIEW REGISTERED STUDENTS
    # ======================================

    def view_students(self):

        students = self.db.get_students()

        if not students:

            messagebox.showinfo(
                "Information",
                "No students registered!"
            )

            return

        details = "REGISTERED STUDENTS\n\n"

        for student in students:

            details += (
                f"Name: {student[1]}\n"
                f"Roll Number: {student[2]}\n"
                f"Department: {student[3]}\n"
                "--------------------------\n"
            )

        messagebox.showinfo(
            "Student List",
            details
        )

    # ======================================
    # REFRESH ATTENDANCE RECORDS
    # ======================================

    def refresh_records(self):

        for item in self.tree.get_children():

            self.tree.delete(item)

        records = self.db.get_attendance()

        for record in records:

            self.tree.insert(
                "",
                "end",
                values=record
            )

    # ======================================
    # CLEAR FIELDS
    # ======================================

    def clear_fields(self):

        self.name_entry.delete(0, tk.END)

        self.roll_entry.delete(0, tk.END)

        self.dept_entry.delete(0, tk.END)

        self.attendance_roll.delete(0, tk.END)

        self.percentage_entry.delete(0, tk.END)

        self.percentage_label.config(
            text="Attendance Report will appear here"
        )

    # ======================================
    # CLOSE APPLICATION
    # ======================================

    def close_app(self):

        self.db.close()

        self.root.destroy()


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AttendanceSystem(root)

    root.mainloop()

