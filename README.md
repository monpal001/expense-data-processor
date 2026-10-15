# Expense Data Processor

A Python application that processes business expenses from a CSV file, calculates expense summaries, and generates a formatted text report.

## Features

- Read and process expense records from a CSV file.
- Represent individual expenses using a Python class.
- Calculate the grand total of all expenses.
- Group expenses by category and calculate category totals.
- Filter expenses exceeding a user-defined threshold.
- Generate a formatted report with a generation timestamp.
- Validate expense data and handle common input errors.

## Requirements

- Python 3
- No external dependencies required.

The application uses only Python's standard library: `csv`, `math`, `sys`, and `datetime`.

## Input Format

The application reads expense data from a file named `expenses.csv`.

The CSV file must contain the following columns, using these exact names:

| Column | Description |
|---|---|
| `description` | Name or description of the expense |
| `amount` | Non-negative numeric expense amount in MAD |
| `category` | Category assigned to the expense |

**Example (`expenses.csv`):**

```csv
description,amount,category
Spotify,40,Subscription
Taxi,65,Transport
Groceries,230,Food
Internet Bill,249,Utilities
```

All fields are required. Amounts must be finite, non-negative numbers.

## How to Run

1. Make sure Python 3 is installed.
2. Place `expenses.csv` in the same directory as `expenses_entry.py`.
3. Open a terminal in the project directory.
4. Run the application:

   ```bash
   python expenses_entry.py
   ```

5. When prompted, enter an expense threshold in MAD.

The application processes the CSV data and creates `expense_report.txt` in the same directory.

## Generated Report

The report contains three sections:

**1. Expense Summary**

The grand total of all recorded expenses.

**2. Expenses by Category**

The total amount spent in each category.

**3. Expenses Above Threshold**

A formatted table containing expenses exceeding the user's selected threshold, including their descriptions, amounts, and categories.

The report also includes a generation timestamp and displays monetary values with two decimal places.

## Error Handling

The application validates input before generating a report.

It handles:

- Missing `expenses.csv` file.
- CSV files containing no expense records.
- Missing or empty expense descriptions, amounts, or categories.
- Non-numeric expense amounts.
- Negative expense amounts.
- Non-finite numeric values, including `nan` and `inf`.
- Invalid, negative, or non-finite threshold inputs.

Invalid expense data causes the application to display an error message and terminate without generating a new report.

If a report already exists, it remains unchanged when expense validation fails.

**Note:** The CSV file must use the specified column headers. Incorrect or missing headers are not currently handled by the application's validation logic.

## Technologies Used

- **Python 3**
- Object-Oriented Programming (OOP)
- CSV processing
- File I/O
- Dictionaries and data aggregation
- Exception handling
- Input validation
- Date and time formatting

## Project Purpose

This project was developed as a practical Python exercise focused on building a small, reliable data-processing application.

It demonstrates fundamental programming concepts applied to a realistic business expense reporting workflow.