

import tkinter as tk
from tkinter import messagebox
import sqlite3
from loan_functions import (
    calculate_results,
    save_to_txt,
    read_txt_file,
    create_database,
    save_to_database,
    view_database_records,
    generate_html_report,
)

# Stores the latest valid calculation
current_record = None


def calculate_loan():
    """Read inputs, validate them, calculate results, and display outputs."""
    global current_record

    try:
        loan_amount = float(loan_amount_entry.get())
        annual_rate = float(annual_rate_entry.get())
        loan_years = int(loan_years_entry.get())
        monthly_income = float(monthly_income_entry.get())
        monthly_expenses = float(monthly_expenses_entry.get())

        # Validate input values
        if loan_amount <= 0:
            raise ValueError("Loan amount must be greater than 0.")
        if annual_rate < 0:
            raise ValueError("Annual interest rate must be 0 or greater.")
        if loan_years <= 0:
            raise ValueError("Loan term must be greater than 0.")
        if monthly_income < 0:
            raise ValueError("Monthly income must be 0 or greater.")
        if monthly_expenses < 0:
            raise ValueError("Monthly expenses must be 0 or greater.")

        # Calculate the loan results
        current_record = calculate_results(
            loan_amount,
            annual_rate,
            loan_years,
            monthly_income,
            monthly_expenses,
        )

        # Display results in GUI
        monthly_repayment_var.set(f"${current_record['monthly_repayment']:,.2f}")
        total_repayment_var.set(f"${current_record['total_repayment']:,.2f}")
        total_interest_var.set(f"${current_record['total_interest']:,.2f}")
        monthly_surplus_var.set(f"${current_record['monthly_surplus']:,.2f}")
        affordability_var.set(current_record["affordability"])

    except ValueError as error:
        messagebox.showerror("Invalid Input", str(error))


def save_current_to_txt():
    """Save the latest calculation to a text file."""
    if current_record is None:
        messagebox.showwarning("No Data", "Please calculate the loan first.")
        return

    try:
        save_to_txt(current_record)
        messagebox.showinfo("Saved", "Results saved to loan_report.txt")
    except OSError as error:
        messagebox.showerror("File Error", f"Unable to save text file.\n{error}")


def read_saved_txt():
    """Read previously saved text records."""
    try:
        content = read_txt_file()
        show_text_window("Saved TXT Records", content)
    except FileNotFoundError:
        messagebox.showwarning("File Not Found", "No saved text file was found yet.")
    except OSError as error:
        messagebox.showerror("File Error", f"Unable to read text file.\n{error}")


def save_current_to_database():
    """Save the latest calculation to the SQLite database."""
    if current_record is None:
        messagebox.showwarning("No Data", "Please calculate the loan first.")
        return

    try:
        save_to_database(current_record)
        messagebox.showinfo("Saved", "Record saved to the database.")
    except sqlite3.Error as error:
        messagebox.showerror("Database Error", f"Unable to save record.\n{error}")


def display_database_records():
    """Retrieve and display database records."""
    try:
        output = view_database_records()
        show_text_window("Database Records", output)
    except sqlite3.Error as error:
        messagebox.showerror("Database Error", f"Unable to retrieve records.\n{error}")


def create_html_report():
    """Generate an HTML report for the latest calculation."""
    if current_record is None:
        messagebox.showwarning("No Data", "Please calculate the loan first.")
        return

    try:
        generate_html_report(current_record)
        messagebox.showinfo("HTML Report", "HTML report generated: loan_report.html")
    except OSError as error:
        messagebox.showerror("File Error", f"Unable to generate HTML report.\n{error}")


def show_text_window(title, content):
    """Open a window to display long text."""
    window = tk.Toplevel(root)
    window.title(title)
    window.geometry("700x450")

    text_box = tk.Text(window, wrap="word")
    text_box.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
    text_box.insert("1.0", content)
    text_box.config(state="disabled")

    window.rowconfigure(0, weight=1)
    window.columnconfigure(0, weight=1)


def clear_fields():
    """Clear all input and output fields."""
    global current_record
    current_record = None

    loan_amount_entry.delete(0, tk.END)
    annual_rate_entry.delete(0, tk.END)
    loan_years_entry.delete(0, tk.END)
    monthly_income_entry.delete(0, tk.END)
    monthly_expenses_entry.delete(0, tk.END)

    monthly_repayment_var.set("")
    total_repayment_var.set("")
    total_interest_var.set("")
    monthly_surplus_var.set("")
    affordability_var.set("")


def exit_program():
    """Close the program."""
    answer = messagebox.askyesno("Exit", "Do you want to exit the program?")
    if answer:
        root.destroy()


# ============================================
# Tkinter GUI
# ============================================

root = tk.Tk()
root.title("Business Loan Decision Support System")
root.geometry("650x530")

# Create database tables when the program starts
create_database()

title_label = tk.Label(
    root,
    text="Business Loan Decision Support System",
    font=("Arial", 16, "bold"),
)
title_label.grid(row=0, column=0, columnspan=3, padx=10, pady=15)

# Input labels
tk.Label(root, text="Loan amount ($):").grid(row=1, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, text="Annual interest rate (%):").grid(row=2, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, text="Loan term (years):").grid(row=3, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, text="Monthly income ($):").grid(row=4, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, text="Monthly expenses ($):").grid(row=5, column=0, padx=10, pady=5, sticky="w")

# Entry boxes
loan_amount_entry = tk.Entry(root)
annual_rate_entry = tk.Entry(root)
loan_years_entry = tk.Entry(root)
monthly_income_entry = tk.Entry(root)
monthly_expenses_entry = tk.Entry(root)

loan_amount_entry.grid(row=1, column=1, padx=10, pady=5)
annual_rate_entry.grid(row=2, column=1, padx=10, pady=5)
loan_years_entry.grid(row=3, column=1, padx=10, pady=5)
monthly_income_entry.grid(row=4, column=1, padx=10, pady=5)
monthly_expenses_entry.grid(row=5, column=1, padx=10, pady=5)

# Output variables
monthly_repayment_var = tk.StringVar()
total_repayment_var = tk.StringVar()
total_interest_var = tk.StringVar()
monthly_surplus_var = tk.StringVar()
affordability_var = tk.StringVar()

# Output labels
tk.Label(root, text="Monthly repayment:").grid(row=7, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, textvariable=monthly_repayment_var).grid(row=7, column=1, padx=10, pady=5, sticky="w")

tk.Label(root, text="Total repayment:").grid(row=8, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, textvariable=total_repayment_var).grid(row=8, column=1, padx=10, pady=5, sticky="w")

tk.Label(root, text="Total interest paid:").grid(row=9, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, textvariable=total_interest_var).grid(row=9, column=1, padx=10, pady=5, sticky="w")

tk.Label(root, text="Monthly cash surplus:").grid(row=10, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, textvariable=monthly_surplus_var).grid(row=10, column=1, padx=10, pady=5, sticky="w")

tk.Label(root, text="Affordability result:").grid(row=11, column=0, padx=10, pady=5, sticky="w")
tk.Label(root, textvariable=affordability_var).grid(row=11, column=1, padx=10, pady=5, sticky="w")

# Buttons
tk.Button(root, text="Calculate", command=calculate_loan, width=22).grid(row=13, column=0, padx=10, pady=6)
tk.Button(root, text="Save to TXT", command=save_current_to_txt, width=22).grid(row=13, column=1, padx=10, pady=6)

tk.Button(root, text="Read TXT", command=read_saved_txt, width=22).grid(row=14, column=0, padx=10, pady=6)
tk.Button(root, text="Save to Database", command=save_current_to_database, width=22).grid(row=14, column=1, padx=10, pady=6)

tk.Button(root, text="View Database Records", command=display_database_records, width=22).grid(row=15, column=0, padx=10, pady=6)
tk.Button(root, text="Generate HTML Report", command=create_html_report, width=22).grid(row=15, column=1, padx=10, pady=6)

tk.Button(root, text="Clear", command=clear_fields, width=22).grid(row=16, column=0, padx=10, pady=6)
tk.Button(root, text="Exit", command=exit_program, width=22).grid(row=16, column=1, padx=10, pady=6)

root.mainloop()