# Business Loan Decision Support System

**Assessment 4 — Python desktop application**

A coursework desktop application for exploring loan repayment and affordability using user-entered loan amount, annual interest rate, loan term, monthly income, and monthly expenses.

## Features

- Tkinter graphical interface and numeric input validation.
- Monthly repayment, total repayment, interest, and monthly cash-surplus calculations.
- Simple affordability classification based on monthly surplus.
- SQLite database storage and record retrieval.
- Export and read text reports; generate HTML reports.
- Separate GUI and calculation/storage functions.

## Run locally

Requires Python 3 with Tkinter available (included with many desktop Python distributions). SQLite is provided by Python's standard library.

```bash
python assignment4_loan_planner.py
```

Run from this project directory. The app creates its own local database and report files; no existing financial records are distributed.

## Skills

GUI development, modular programming, exception handling, SQL, data persistence, and report generation.

This is an educational calculator, not a lending decision service or financial advice.
