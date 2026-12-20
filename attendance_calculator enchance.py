
import tkinter as tk
from tkinter import messagebox


# ==========================================
# STUDENT ATTENDANCE CALCULATOR
# ==========================================

class AttendanceCalculator:

    def __init__(self, root):

        self.root = root

        self.root.title("Student Attendance Calculator")

        self.root.geometry("550x550")

        self.root.configure(bg="#eef2f7")

        self.setup_gui()

    # ======================================
    # GUI DESIGN
    # ======================================

    def setup_gui(self):

        # Main Heading

        title = tk.Label(
            self.root,
            text="STUDENT ATTENDANCE CALCULATOR",
            font=("Arial", 17, "bold"),
            bg="#243b55",
            fg="white",
            pady=20
        )

        title.pack(fill="x")

        # Main Frame

        main_frame = tk.Frame(
            self.root,
            bg="white",
            padx=30,
            pady=25
        )

        main_frame.pack(
            padx=30,
            pady=30,
            fill="both",
            expand=True
        )

        # Student Name

        tk.Label(
            main_frame,
            text="Student Name:",
            font=("Arial", 11),
            bg="white"
        ).pack(anchor="w", pady=5)

        self.name_entry = tk.Entry(
            main_frame,
            font=("Arial", 12),
            width=35
        )

        self.name_entry.pack(pady=5)

        # Roll Number

        tk.Label(
            main_frame,
            text="Roll Number:",
            font=("Arial", 11),
            bg="white"
        ).pack(anchor="w", pady=5)

        self.roll_entry = tk.Entry(
            main_frame,
            font=("Arial", 12),
            width=35
        )

        self.roll_entry.pack(pady=5)

        # Total Working Days

        tk.Label(
            main_frame,
            text="Total Working Days:",
            font=("Arial", 11),
            bg="white"
        ).pack(anchor="w", pady=5)

        self.total_entry = tk.Entry(
            main_frame,
            font=("Arial", 12),
            width=35
        )

        self.total_entry.pack(pady=5)

        # Present Days

        tk.Label(
            main_frame,
            text="Number of Days Present:",
            font=("Arial", 11),
            bg="white"
        ).pack(anchor="w", pady=5)

        self.present_entry = tk.Entry(
            main_frame,
            font=("Arial", 12),
            width=35
        )

        self.present_entry.pack(pady=5)

        # Calculate Button

        calculate_button = tk.Button(
            main_frame,
            text="CALCULATE ATTENDANCE",
            font=("Arial", 11, "bold"),
            bg="#2874a6",
            fg="white",
            padx=15,
            pady=10,
            command=self.calculate_attendance
        )

        calculate_button.pack(pady=18)

        # Result Label

        self.result_label = tk.Label(
            main_frame,
            text="Your attendance result will appear here",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#243b55",
            justify="left"
        )

        self.result_label.pack(pady=10)

        # Clear Button

        clear_button = tk.Button(
            main_frame,
            text="CLEAR ALL",
            font=("Arial", 10, "bold"),
            bg="#c0392b",
            fg="white",
            padx=20,
            command=self.clear_fields
        )

        clear_button.pack(pady=10)

    # ======================================
    # ATTENDANCE CALCULATION
    # ======================================

    def calculate_attendance(self):

        name = self.name_entry.get().strip()

        roll = self.roll_entry.get().strip()

        total = self.total_entry.get().strip()

        present = self.present_entry.get().strip()

        # Check empty fields

        if not name or not roll or not total or not present:

            messagebox.showwarning(
                "Missing Information",
                "Please fill all the fields!"
            )

            return

        try:

            total_days = int(total)

            present_days = int(present)

            # Validate total days

            if total_days <= 0:

                messagebox.showerror(
                    "Invalid Input",
                    "Total working days must be greater than zero!"
                )

                return

            # Validate present days

            if present_days < 0 or present_days > total_days:

                messagebox.showerror(
                    "Invalid Input",
                    "Present days cannot be greater than total days!"
                )

                return

            # Calculate absent days

            absent_days = total_days - present_days

            # Calculate attendance percentage

            percentage = (
                present_days / total_days
            ) * 100

            # Check 75 percent eligibility

            if percentage >= 75:

                status = "ELIGIBLE"

                color = "#239b56"

            else:

                status = "NOT ELIGIBLE"

                color = "#c0392b"

            # Calculate required additional classes

            required_days = 0

            if percentage < 75:

                required_days = max(
                    0,
                    (3 * total_days - 4 * present_days + 3) // 1
                )

                required_days = int(
                    required_days
                )

            # Display result

            result = (
                f"STUDENT ATTENDANCE REPORT\n\n"
                f"Student Name: {name}\n"
                f"Roll Number: {roll}\n\n"
                f"Total Working Days: {total_days}\n"
                f"Present Days: {present_days}\n"
                f"Absent Days: {absent_days}\n\n"
                f"Attendance Percentage: {percentage:.2f}%\n\n"
                f"Status: {status}"
            )

            if percentage < 75:

                result += (
                    f"\n\nAttend next {required_days} "
                    f"consecutive classes to reach 75%."
                )

            self.result_label.config(
                text=result,
                fg=color
            )

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Please enter valid whole numbers!"
            )

    # ======================================
    # CLEAR ALL FIELDS
    # ======================================

    def clear_fields(self):

        self.name_entry.delete(0, tk.END)

        self.roll_entry.delete(0, tk.END)

        self.total_entry.delete(0, tk.END)

        self.present_entry.delete(0, tk.END)

        self.result_label.config(
            text="Your attendance result will appear here",
            fg="#243b55"
        )


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    app = AttendanceCalculator(root)

    root.mainloop()
