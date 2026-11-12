# Expense Data Processor

A Python application that reads business expenses from a CSV file, validates expense records, calculates financial summaries, and generates a formatted text report.

The project demonstrates Python fundamentals, object-oriented programming, modular application design, input validation, and automated testing.

## Features

- Read and process expense records from a CSV file.
- Represent individual expenses using an `ExpenseEntry` class.
- Validate CSV headers, records, and expense values.
- Calculate the grand total of all expenses.
- Group expenses by category and calculate category totals.
- Calculate reimbursable and non-reimbursable expense totals.
- Filter expenses exceeding a user-defined threshold.
- Generate a formatted text report with a generation timestamp.
- Handle common invalid inputs with descriptive error messages.
- Verify application logic and CSV validation using automated tests.

## Requirements

- Python 3
- No external dependencies required to run the application.

The application uses Python's standard library, including `csv`, `math`, `sys`, and `datetime`.

For development and testing, `pytest` and `mypy` are used separately.

## Project Structure

```text
day20_expense_data_processor/
├── expense_entry.py
├── expense_csv.py
├── expense_model.py
├── expense_report.py
├── expenses.csv
├── expense_report.txt
├── tests/
│   ├── test_expense_csv.py
│   └── test_expense_report.py
└── README.md
```

### Module Responsibilities

| File | Responsibility |
|---|---|
| `expense_entry.py` | Main application, user input, and report generation |
| `expense_csv.py` | CSV loading, validation, and conversion into expense objects |
| `expense_model.py` | `ExpenseEntry` class definition |
| `expense_report.py` | Expense calculations and filtering |
| `tests/test_expense_csv.py` | Automated CSV validation tests |
| `tests/test_expense_report.py` | Automated business-logic tests |

The application separates data loading, validation, calculation, and report generation into dedicated modules.

## Input Format

The application reads expense records from a file named `expenses.csv`.

The CSV file must contain the following four required columns, using these exact names:

| Column | Description |
|---|---|
| `description` | Name or description of the expense |
| `amount` | Non-negative, finite numeric amount in MAD |
| `category` | Category assigned to the expense |
| `reimbursable` | Whether the expense is reimbursable (`True` or `False`) |

**Example (`expenses.csv`):**

```csv
description,amount,category,reimbursable
Spotify,40,Subscription,False
Taxi,65,Transport,True
Groceries,230,Food,False
Internet Bill,249,Utilities,True
```

### Input Rules

- All four required columns must be present.
- Duplicate column headers are rejected.
- Records containing more fields than the header defines are rejected.
- The CSV file must contain at least one expense record.
- Required field values cannot be missing, empty, or whitespace-only.
- Amounts must be valid, non-negative, finite numbers.
- Reimbursable values must be `True` or `False`, case-insensitively.

Invalid expense records are rejected with descriptive validation errors.

## How to Run

1. Ensure Python 3 is installed.
2. Place `expenses.csv` in the project directory.
3. Open a terminal in the project directory.
4. Run the application:

```bash
python3 expense_entry.py
```

5. When prompted, enter a non-negative, finite expense threshold in MAD.

The application processes the expense records and generates `expense_report.txt` in the project directory.

## Generated Report

The generated report includes a timestamp and four main sections.

### 1. Grand Total

Calculates the total value of all recorded expenses.

### 2. Expenses by Category

Groups expenses by category and calculates the amount spent in each category.

### 3. Expenses Above Threshold

Lists expenses whose amounts exceed the user-defined threshold.

The output includes relevant expense information, such as descriptions, amounts, and categories.

Expenses equal to the threshold are excluded.

### 4. Reimbursable and Non-Reimbursable Totals

Calculates separate totals for expenses marked as reimbursable and non-reimbursable.

Monetary values are displayed in MAD with two decimal places.

**Note:** Displaying two decimal places does not guarantee exact decimal arithmetic. See Known Limitations.

## Error Handling

The application performs input validation before generating a report.

### CSV Validation

The CSV loader handles:

- Missing `expenses.csv` files.
- Empty CSV files or missing header rows.
- CSV files containing no expense records.
- Missing required column headers.
- Duplicate column headers.
- Records containing surplus fields.
- Missing, empty, or whitespace-only required values.
- Non-numeric expense amounts.
- Negative expense amounts.
- Non-finite amounts, including `NaN` and infinity.
- Invalid reimbursable values.

Invalid expense data raises `CSVValidationError` with a message describing the validation failure.

Missing input files are handled separately through `FileNotFoundError`.

### Threshold Validation

The application rejects invalid threshold inputs, including:

- Non-numeric values.
- Negative numbers.
- Non-finite values.

The application requests another threshold when invalid input is provided.

### Report Generation

CSV validation occurs before the report output file is opened.

Consequently, CSV validation failures do not overwrite an existing report.

However, report writing is not currently atomic. A filesystem or write failure during report generation may leave the existing report truncated or incomplete.

## Automated Testing

The project includes automated tests using `pytest`.

The test suite covers:

- Grand total calculations.
- Category-based expense aggregation.
- Reimbursable and non-reimbursable totals.
- Threshold filtering and boundary conditions.
- Successful CSV loading and object creation.
- Empty CSV files and missing records.
- Missing and duplicate CSV headers.
- Missing, empty, and whitespace-only record fields.
- Invalid, negative, and non-finite amounts.
- Invalid reimbursable values.
- Missing CSV files.
- CSV records containing surplus fields.

The tests use pytest features including parameterization, fixtures, temporary files, and exception assertions.

### Run All Tests

With pytest installed in the development environment:

```bash
python3 -m pytest -v
```

**Latest verified result (Day 22):**

```text
41 passed in 0.36s
```

### Static Type Checking

The project also uses Mypy to check type consistency across its application modules.

```bash
python3 -m mypy expense_entry.py expense_csv.py expense_model.py expense_report.py
```

**Latest verified result:**

```text
Success: no issues found in 4 source files
```

Passing tests and static analysis checks do not guarantee the absence of untested defects.

## Known Limitations

The application is a learning project and is not currently intended for production financial accounting.

The following limitations were identified during code review and remain unresolved.

### 1. Floating-Point Monetary Precision

Expense amounts and calculations use Python's `float` type.

Binary floating-point arithmetic can produce rounding inaccuracies, even when working with decimal monetary values.

**Planned improvement:** Define monetary precision and rounding requirements, then use `Decimal` or integer cents for calculations.

### 2. Extreme Numeric Values

Individual amounts are checked for finite values, but accumulated totals are not independently validated against overflow.

Extremely large valid inputs may produce infinite aggregate results.

**Planned improvement:** Establish supported monetary limits and validate aggregate calculations.

### 3. Malformed CSV Quoting

The CSV parser currently uses permissive parsing behavior and may accept certain malformed quoted fields.

**Planned improvement:** Introduce strict CSV parsing and handle parser errors with descriptive validation messages.

### 4. Incomplete Filesystem and Encoding Error Handling

Some decoding, file-reading, permission, and report-writing failures may produce unhandled exceptions.

**Planned improvement:** Handle expected input/output failures at the appropriate application boundaries.

### 5. Non-Atomic Report Writing

Report generation writes directly to the destination file.

If writing fails after the file has been opened, an existing report may be overwritten or left incomplete.

**Planned improvement:** Write reports to a temporary file and replace the destination only after successful completion.

### 6. Untrusted Text in Reports

Expense descriptions and categories may contain embedded newline or control characters.

These values can interfere with report formatting or make the output misleading.

**Planned improvement:** Escape or restrict control characters when rendering text reports.

### 7. Model-Level Validation

The `ExpenseEntry` class relies on the CSV loader to validate incoming data.

Objects created directly outside the CSV workflow are not guaranteed to satisfy the same validation rules.

**Planned improvement:** Consider enforcing data invariants at object construction if the model is reused by other application components.

### 8. Automated End-to-End Coverage

The existing automated tests primarily cover CSV validation and business-logic functions.

The complete interactive CLI workflow and generated report contents have been manually verified but are not yet covered by dedicated automated integration tests.

**Planned improvement:** Add tests for CLI behavior, output generation, error handling, and report preservation on failure.

## Technologies and Concepts Used

- Python 3
- Object-Oriented Programming (OOP)
- Modular software design
- CSV processing
- File I/O
- Dictionaries and data aggregation
- Exception handling
- Input validation
- Type hints
- Pytest
- Parameterized testing
- Fixtures and temporary test files
- Test-Driven Development (TDD)
- Mypy static type checking
- AI-assisted code review
- Git version control

## Project Purpose

This project was developed as a practical Python software engineering exercise.

Its objectives were to build a functional expense-processing application, separate responsibilities into reusable modules, implement defensive input validation, and develop automated testing skills.

During development, automated tests were used to verify business logic, validate CSV inputs, and reproduce and correct a confirmed surplus-field validation defect.

The project demonstrates the progression from writing functional code to testing, reviewing, and improving its reliability.

Further hardening is required before using the application for production financial reporting.