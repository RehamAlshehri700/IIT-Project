# ============================================
# Business Loan Decision Support System
# Functions File
# ============================================

import sqlite3
from datetime import datetime

TXT_FILE = "loan_report.txt"
HTML_FILE = "loan_report.html"
DB_FILE = "loan_system.db"


def calculate_results(loan_amount, annual_rate, loan_years, monthly_income, monthly_expenses):
    """Calculate all loan results and return them in a dictionary."""
    monthly_rate = annual_rate / (100 * 12)
    number_of_payments = loan_years * 12

    # If annual interest rate is zero, use the simple formula
    if annual_rate == 0:
        monthly_repayment = loan_amount / number_of_payments
    else:
        monthly_repayment = (
            loan_amount * monthly_rate * (1 + monthly_rate) ** number_of_payments
        ) / ((1 + monthly_rate) ** number_of_payments - 1)

    total_repayment = monthly_repayment * number_of_payments
    total_interest = total_repayment - loan_amount
    monthly_surplus = monthly_income - monthly_expenses - monthly_repayment

    if monthly_surplus >= 0:
        affordability = "Affordable"
    else:
        affordability = "Not Affordable"

    return {
        "calculation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "loan_amount": loan_amount,
        "annual_rate": annual_rate,
        "loan_years": loan_years,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_repayment": monthly_repayment,
        "total_repayment": total_repayment,
        "total_interest": total_interest,
        "monthly_surplus": monthly_surplus,
        "affordability": affordability,
    }


# ============================================
# Text File Functions
# ============================================

def save_to_txt(record):
    """Save the loan calculation results to loan_report.txt."""
    with open(TXT_FILE, "a", encoding="utf-8") as file:
        file.write("Business Loan Decision Support System\n")
        file.write(f"Date: {record['calculation_date']}\n")
        file.write(f"Loan amount: ${record['loan_amount']:,.2f}\n")
        file.write(f"Annual interest rate: {record['annual_rate']:.2f}%\n")
        file.write(f"Loan term: {record['loan_years']} years\n")
        file.write(f"Monthly income: ${record['monthly_income']:,.2f}\n")
        file.write(f"Monthly expenses: ${record['monthly_expenses']:,.2f}\n")
        file.write(f"Monthly repayment: ${record['monthly_repayment']:,.2f}\n")
        file.write(f"Total repayment: ${record['total_repayment']:,.2f}\n")
        file.write(f"Total interest paid: ${record['total_interest']:,.2f}\n")
        file.write(f"Monthly cash surplus: ${record['monthly_surplus']:,.2f}\n")
        file.write(f"Affordability result: {record['affordability']}\n")
        file.write("-" * 45 + "\n")


def read_txt_file():
    """Read previously saved records from loan_report.txt."""
    with open(TXT_FILE, "r", encoding="utf-8") as file:
        content = file.read()

    if not content:
        return "The text file is empty."
    return content


# ============================================
# Database and SQL Functions
# ============================================

def create_database():
    """Create at least two database tables if they do not already exist."""
    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    # Table 1
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS loan_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            calculation_date TEXT,
            loan_amount REAL,
            annual_rate REAL,
            loan_years INTEGER,
            monthly_income REAL,
            monthly_expenses REAL,
            monthly_repayment REAL,
            total_repayment REAL,
            total_interest REAL,
            monthly_surplus REAL,
            affordability TEXT
        )
        """
    )

    # Table 2
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS calculation_notes (
            note_id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id INTEGER,
            note_text TEXT,
            FOREIGN KEY (loan_id) REFERENCES loan_records(id)
        )
        """
    )

    connection.commit()
    connection.close()


def save_to_database(record):
    """Insert the current loan calculation record into the database."""
    create_database()

    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO loan_records (
            calculation_date, loan_amount, annual_rate, loan_years,
            monthly_income, monthly_expenses, monthly_repayment,
            total_repayment, total_interest, monthly_surplus, affordability
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record["calculation_date"],
            record["loan_amount"],
            record["annual_rate"],
            record["loan_years"],
            record["monthly_income"],
            record["monthly_expenses"],
            record["monthly_repayment"],
            record["total_repayment"],
            record["total_interest"],
            record["monthly_surplus"],
            record["affordability"],
        ),
    )

    loan_id = cursor.lastrowid

    cursor.execute(
        """
        INSERT INTO calculation_notes (loan_id, note_text)
        VALUES (?, ?)
        """,
        (loan_id, "Loan calculation saved from the GUI."),
    )

    connection.commit()
    connection.close()


def view_database_records():
    """Retrieve records using SQL, including a multi-table query, calculated field, and aggregates."""
    create_database()

    connection = sqlite3.connect(DB_FILE)
    cursor = connection.cursor()

    # Multi-table query with a calculated field
    cursor.execute(
        """
        SELECT
            l.id,
            l.calculation_date,
            l.loan_amount,
            l.annual_rate,
            l.monthly_repayment,
            (l.monthly_income - l.monthly_expenses) AS cash_before_loan,
            l.monthly_surplus,
            l.affordability,
            n.note_text
        FROM loan_records AS l
        LEFT JOIN calculation_notes AS n
        ON l.id = n.loan_id
        ORDER BY l.id DESC
        """
    )
    records = cursor.fetchall()

    # Aggregate query
    cursor.execute(
        """
        SELECT
            COUNT(*),
            AVG(monthly_repayment),
            SUM(total_interest)
        FROM loan_records
        """
    )
    summary = cursor.fetchone()

    connection.close()

    if not records:
        return "No database records found yet."

    output = "DATABASE RECORDS\n"
    output += "=" * 80 + "\n"

    for record in records:
        output += (
            f"ID: {record[0]}\n"
            f"Date: {record[1]}\n"
            f"Loan Amount: ${record[2]:,.2f}\n"
            f"Annual Rate: {record[3]:.2f}%\n"
            f"Monthly Repayment: ${record[4]:,.2f}\n"
            f"Cash Before Loan: ${record[5]:,.2f}\n"
            f"Monthly Surplus: ${record[6]:,.2f}\n"
            f"Affordability: {record[7]}\n"
            f"Note: {record[8]}\n"
            + "-" * 80 + "\n"
        )

    output += "\nAGGREGATE SUMMARY\n"
    output += "=" * 80 + "\n"
    output += f"Total records: {summary[0]}\n"
    output += f"Average monthly repayment: ${summary[1] or 0:,.2f}\n"
    output += f"Total interest across all saved records: ${summary[2] or 0:,.2f}\n"

    return output


# ============================================
# HTML Report Function
# ============================================

def generate_html_report(record):
    """Generate loan_report.html using Python."""
    html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Business Loan Report</title>
</head>
<body>
    <h1>Business Loan Decision Support System</h1>
    <p><strong>Report date:</strong> {record['calculation_date']}</p>

    <h2>Input Values</h2>
    <table border="1" cellpadding="8">
        <tr><th>Input</th><th>Value</th></tr>
        <tr><td>Loan amount</td><td>${record['loan_amount']:,.2f}</td></tr>
        <tr><td>Annual interest rate</td><td>{record['annual_rate']:.2f}%</td></tr>
        <tr><td>Loan term</td><td>{record['loan_years']} years</td></tr>
        <tr><td>Monthly income</td><td>${record['monthly_income']:,.2f}</td></tr>
        <tr><td>Monthly expenses</td><td>${record['monthly_expenses']:,.2f}</td></tr>
    </table>

    <h2>Calculated Results</h2>
    <table border="1" cellpadding="8">
        <tr><th>Result</th><th>Value</th></tr>
        <tr><td>Monthly repayment</td><td>${record['monthly_repayment']:,.2f}</td></tr>
        <tr><td>Total repayment</td><td>${record['total_repayment']:,.2f}</td></tr>
        <tr><td>Total interest paid</td><td>${record['total_interest']:,.2f}</td></tr>
        <tr><td>Monthly cash surplus</td><td>${record['monthly_surplus']:,.2f}</td></tr>
        <tr><td>Affordability result</td><td>{record['affordability']}</td></tr>
    </table>
</body>
</html>
"""
    with open(HTML_FILE, "w", encoding="utf-8") as file:
        file.write(html_content)