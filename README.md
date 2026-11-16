# Expense Data Processor

A Python application that reads business expenses from a CSV file, validates expense records, calculates financial summaries, and generates a formatted text report.

The project demonstrates Python fundamentals, object-oriented programming, modular application design, input validation, automated testing, and Python packaging.

**Last updated:** November 16, 2026 — Day 23 packaging update.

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
- Verify calculations, CSV validation, timestamp behavior, and mocked application workflows with automated tests.
- Install the application as a package and run it using Python's `-m` option.

## Requirements

- Python 3. The Day 23 development environment used Python 3.12.10.
- `pip` for installation.
- `pytest` and `mypy` for development and verification.

The application has no third-party runtime dependencies. It uses Python's standard library, including `csv`, `math`, `sys`, and `datetime`. Build and development tools are separate from runtime dependencies.

## Project Structure

The application uses a `src/` package layout. Key files and directories are:

```text
day20_expense_data_processor/
├── pyproject.toml
├── src/
│   └── expense_data_processor/
│       ├── __init__.py
│       ├── expense_entry.py
│       ├── expense_csv.py
│       ├── expense_model.py
│       └── expense_report.py
├── tests/
├── expenses.csv
├── expense_report.txt          # Generated when the application runs
└── README.md
```

### Module Responsibilities

| File or directory | Responsibility |
|---|---|
| `pyproject.toml` | Package metadata, build configuration, and tool configuration |
| `src/expense_data_processor/__init__.py` | Identifies the application package |
| `src/expense_data_processor/expense_entry.py` | Main application workflow, user input, and report generation |
| `src/expense_data_processor/expense_csv.py` | CSV loading, validation, and conversion into expense objects |
| `src/expense_data_processor/expense_model.py` | `ExpenseEntry` class definition |
| `src/expense_data_processor/expense_report.py` | Expense calculations and filtering |
| `tests/test_expense_csv.py` | Automated CSV validation tests |
| `tests/test_expense_report.py` | Automated business-logic tests |
| `tests/` | Complete test suite, including timestamp and mocked workflow coverage |

The application separates data loading, validation, calculation, and report generation into dedicated modules. Package imports use the `expense_data_processor` namespace.

## Installation

Open a terminal in the project root—the directory containing `pyproject.toml`.

### 1. Create and Activate a Virtual Environment

```bash
python -m venv .venv
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If your system uses `python3` instead of `python`, use `python3` to create the environment. The following commands use the active environment's `python`.

### 2. Install the Package

```bash
python -m pip install -e .
```

This installs the package in editable mode using `pyproject.toml`. Changes to application source files are available without reinstalling the package. Rerun the installation after changing package metadata or build configuration.

### 3. Install Development Tools

To run the tests and type checks:

```bash
python -m pip install pytest mypy
```

## Input Format

The application reads a file named `expenses.csv` from the **current working directory**.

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

After installing the package:

1. Place `expenses.csv` in the project root.
2. Open a terminal in that directory and activate your virtual environment.
3. Run the application:

```bash
python -m expense_data_processor.expense_entry
```

4. When prompted, enter a non-negative, finite expense threshold in MAD.

The application processes the expense records and generates `expense_report.txt` in the current working directory.

Run the module by its package name as shown above. The current entry point is `expense_data_processor.expense_entry`.

Installing the package makes its code importable; it does not change where the application looks for `expenses.csv`. If you run it from another directory, that directory must contain the input file and will receive the generated report.

## Generated Report

The generated report includes a generation timestamp and four main sections:

### 1. Grand Total

Calculates the total value of all recorded expenses.

### 2. Expenses by Category

Groups expenses by category and calculates the amount spent in each category.

### 3. Expenses Above Threshold

Lists expenses whose amounts exceed the user-defined threshold, including relevant information such as descriptions, amounts, and categories. Expenses equal to the threshold are excluded.

### 4. Reimbursable and Non-Reimbursable Totals

Calculates separate totals for expenses marked as reimbursable and non-reimbursable.

Monetary values are displayed in MAD with two decimal places. This formatting does not guarantee exact decimal arithmetic; see Known Limitations.

## Error Handling

### CSV Validation

The CSV loader handles:

- Missing input files.
- Empty CSV files or missing header rows.
- CSV files containing no expense records.
- Missing required column headers.
- Duplicate column headers.
- Records containing surplus fields.
- Missing, empty, or whitespace-only required values.
- Non-numeric, negative, or non-finite expense amounts, including `NaN` and infinity.
- Invalid reimbursable values.

Invalid expense data raises `CSVValidationError` with a message describing the validation failure. Missing input files are handled separately through `FileNotFoundError`.

### Threshold Validation

The application rejects non-numeric, negative, and non-finite threshold inputs. It requests another threshold when invalid input is provided.

### Report Generation

CSV validation occurs before the report output file is opened. Consequently, CSV validation failures do not overwrite an existing report.

Report writing is not currently atomic. A filesystem or write failure during report generation may leave the existing report truncated or incomplete.

## Automated Testing

The project uses `pytest`. Run the following commands from the project root with the package and development tools installed in the active environment.

### Test Coverage

The suite covers:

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
- Report timestamp behavior.
- Application workflow behavior using mocks.

Tests use parameterization, fixtures, temporary files, exception assertions, and mocking. Timestamp and mocked workflow coverage extend the earlier CSV and business-logic tests. Mocked workflow tests exercise application behavior with controlled dependencies; they do not establish complete end-to-end coverage of the installed application.

### Run All Tests

```bash
python -m pytest -v
```

**Latest verified result from the completed Day 23 checks: 47 passing tests.** Execution time varies by environment.

### Static Type Checking

Run mypy against both the application package and the tests:

```bash
python -m mypy src/expense_data_processor tests
```

**Latest verified Day 23 result: no mypy errors.**

The package's source path is configured for mypy in `pyproject.toml`:

```toml
[tool.mypy]
mypy_path = "src"
```

Use the same virtual environment for installation, execution, testing, and type checking. Passing tests and static analysis checks do not guarantee the absence of untested defects.

## Known Limitations

The application is a learning project and is not currently intended for production financial accounting. The following limitations remain after the Day 23 packaging work.

### 1. Floating-Point Monetary Precision

Expense amounts and calculations use Python's `float` type. Binary floating-point arithmetic can produce rounding inaccuracies, even when working with decimal monetary values.

**Planned improvement:** Define monetary precision and rounding requirements, then use `Decimal` or integer cents for calculations.

### 2. Extreme Numeric Values

Individual amounts are checked for finite values, but accumulated totals are not independently validated against overflow. Extremely large valid inputs may produce infinite aggregate results.

**Planned improvement:** Establish supported monetary limits and validate aggregate calculations.

### 3. Malformed CSV Quoting

The CSV parser uses permissive parsing behavior and may accept certain malformed quoted fields.

**Planned improvement:** Introduce strict CSV parsing and handle parser errors with descriptive validation messages.

### 4. Incomplete Filesystem and Encoding Error Handling

Some decoding, file-reading, permission, and report-writing failures may produce unhandled exceptions.

**Planned improvement:** Handle expected input/output failures at the appropriate application boundaries.

### 5. Non-Atomic Report Writing

Report generation writes directly to the destination file. If writing fails after the file has been opened, an existing report may be overwritten or left incomplete. Validating the CSV before opening the report protects against CSV validation failures, but not subsequent write failures.

**Planned improvement:** Write reports to a temporary file and replace the destination only after successful completion.

### 6. Untrusted Text in Reports

Expense descriptions and categories may contain embedded newline or control characters. These values can interfere with report formatting or make the output misleading.

**Planned improvement:** Escape or restrict control characters when rendering text reports.

### 7. Model-Level Validation

The `ExpenseEntry` class relies on the CSV loader to validate incoming data. Objects created directly outside the CSV workflow are not guaranteed to satisfy the same validation rules.

**Planned improvement:** Consider enforcing data invariants at object construction if the model is reused by other application components.

### 8. Incomplete End-to-End Coverage

Automated coverage now includes timestamp behavior and mocked application workflows alongside CSV validation and business logic. These tests do not fully verify the installed application as a separate process with real terminal input and real filesystem operations throughout the workflow.

**Planned improvement:** Add end-to-end tests for module execution, interactive input, generated report contents, and report preservation under relevant failure conditions.

### 9. Fixed File Paths and Interactive Input

The application expects `expenses.csv` in the current working directory and writes `expense_report.txt` there. It prompts interactively for the threshold; configurable command-line input paths are not part of the completed Day 23 implementation.

**Planned improvement:** Introduce command-line configuration on Day 24, beginning with the CSV input path, and prepare the application for shell automation.

## Technologies and Concepts Used

- Python 3 and its standard library
- Object-oriented programming (OOP)
- Modular software design
- Python packaging with a `src/` layout and `pyproject.toml`
- Editable installation with `pip`
- Module execution with `python -m`
- CSV processing and file I/O
- Dictionaries and data aggregation
- Exception handling and input validation
- Type hints and mypy static type checking
- Pytest and parameterized testing
- Fixtures and temporary test files
- Mocking and timestamp testing
- Test-driven development (TDD)
- AI-assisted code review
- Git version control

## Project Purpose

This project was developed as a practical Python software engineering exercise. Its objectives are to build a functional expense-processing application, separate responsibilities into reusable modules, implement defensive input validation, and develop automated testing and packaging skills.

During development, automated tests were used to verify business logic, validate CSV inputs, and reproduce and correct a confirmed surplus-field validation defect. Day 23 added the packaged `src/` layout, editable installation, package-based execution, and expanded automated verification.

The project demonstrates the progression from writing functional code to testing, packaging, reviewing, and improving its reliability. Further hardening is required before using the application for production financial reporting.
