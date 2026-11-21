# Expense Data Processor

A Python application that reads business expenses from a CSV file, validates expense records, calculates financial summaries, and generates a formatted text report.

The project demonstrates Python fundamentals, object-oriented programming, modular application design, input validation, automated testing, and Python packaging.

**Last updated:** November 21, 2026 — Day 24 command-line interface and report safety.

## Features

- Choose the input CSV and output report on the command line. The application runs without interactive prompts.
- Represent individual expenses using an `ExpenseEntry` class.
- Validate CSV headers, records, and expense values.
- Calculate the grand total of all expenses.
- Group expenses by category and calculate category totals.
- Calculate reimbursable and non-reimbursable expense totals.
- Filter expenses above a configurable threshold (default 200 MAD).
- Generate a formatted text report with a generation timestamp.
- Publish the completed report atomically, protect the input file, and require explicit permission to replace an existing report.
- Verify calculations, CSV validation, report timestamps, and CLI behavior with unit and subprocess integration tests.
- Install the application as a package and run it using Python's `-m` option.

## Requirements

- Python 3 (the documented development environment used Python 3.12.10).
- `pip` for installation.
- `pytest` and `mypy` for development and verification.

The application has no third-party runtime dependencies. It uses Python's standard library, including `argparse`, `csv`, `math`, `datetime`, and `os`. Build and development tools are separate from runtime dependencies.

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
├── expenses.csv                # Sample input for the commands below
└── README.md
```

### Module Responsibilities

| File or directory | Responsibility |
|---|---|
| `pyproject.toml` | Package metadata, build configuration, and tool configuration |
| `src/expense_data_processor/__init__.py` | Identifies the application package |
| `src/expense_data_processor/expense_entry.py` | Command-line parsing, path checks, and application workflow |
| `src/expense_data_processor/expense_csv.py` | CSV loading, validation, and conversion into expense objects |
| `src/expense_data_processor/expense_model.py` | `ExpenseEntry` class definition |
| `src/expense_data_processor/expense_report.py` | Expense calculations, filtering, and atomic report writing |
| `tests/test_expense_csv.py` | Automated CSV validation tests |
| `tests/test_expense_report.py` | Automated business-logic tests |
| `tests/test_expense_entry.py` | CLI behavior and subprocess integration tests |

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
.\.venv\Scripts\Activate.ps1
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

Pass the path to a UTF-8 CSV file with `--input`.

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

With the package installed and your virtual environment active, run the following command from the directory containing the example CSV. Choose a new filename for the report.

```bash
python -m expense_data_processor.expense_entry --input expenses.csv --output expense_report.txt
```

| Argument | Required | Meaning |
|---|---|---|
| `--input PATH` | Yes | UTF-8 expense CSV to read |
| `--output PATH` | Yes | Destination for the text report |
| `--threshold AMOUNT` | No | Include expenses strictly above this amount in the filtered section. Defaults to 200 MAD. |
| `--overwrite` | No | Allow replacement of an existing report at the output path. The input file is always protected. |

Both paths can be absolute or relative to the current working directory. Quote paths that contain spaces. All options are supplied on the command line.

To regenerate the same report with a threshold of 240 MAD, explicitly authorize replacement. With the sample CSV, only Internet Bill (249 MAD) appears in the filtered section. The totals still include all four expenses.

```bash
python -m expense_data_processor.expense_entry --input expenses.csv --output expense_report.txt --threshold 240 --overwrite
```

To display the command-line help, run:

```bash
python -m expense_data_processor.expense_entry --help
```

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

Monetary values are displayed in MAD with two decimal places. For the example CSV, the grand total is 584.00 MAD, of which 314.00 MAD is reimbursable and 270.00 MAD is non-reimbursable.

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

Invalid expense data raises `CSVValidationError`. The loader also converts invalid UTF-8 (`UnicodeDecodeError`) and errors raised by the CSV parser (`csv.Error`) into descriptive `CSVValidationError` messages. A missing input file is handled separately through `FileNotFoundError`. These failures occur before report publication.

### Command-Line Validation

Missing required arguments and invalid threshold values are command-line errors. For example, a negative amount, `NaN`, or infinity is rejected. `argparse` prints a diagnostic and exits with status 2. To correct the arguments, rerun the command.

### Input and Output File Identity

The application rejects an output path that refers to the input file, even with `--overwrite`. This includes the same pathname, an equivalent relative or absolute path, and an existing symbolic link or hard link to the input.

### Report Generation

After validating the CSV, the writer creates a temporary file in the destination directory, writes the report, flushes the Python buffer, and calls `os.fsync()` on the temporary file. Only then does it publish the completed report at the requested output path.

| Overwrite permission | Publication behavior |
|---|---|
| Default | `os.link()` creates the output name as a hard link to the completed file. If the name already exists, publication fails and preserves the existing file. This also protects a file created by another process while the report was being written. |
| `--overwrite` | `os.replace()` atomically moves the completed file into place, replacing any existing report at that path. |

Expected write and publication failures are reported through `ReportWriteError`. A failure before publication leaves any existing report intact. The writer attempts to remove any remaining temporary file after both success and failure. The default publication method requires hard-link support on the destination filesystem.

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

Tests use parameterization, fixtures, temporary files, exception assertions, and mocking. Subprocess integration tests launch the module with command-line arguments and exercise report generation with real input and output files. The suite also covers argument validation, input/output file identity, overwrite authorization, CSV decoding and parser failures, report preservation on write failures, and temporary-file cleanup.

### Run All Tests

```bash
python -m pytest -v
```

**Verified Day 24 result (November 20, 2026):** 66 passed in 3.49s.

### Static Type Checking

Run mypy against the application source:

```bash
python -m mypy src
```

Verified Day 24 output:

```text
Success: no issues found in 5 source files
```

The package's source path is configured for mypy in `pyproject.toml`:

```toml
[tool.mypy]
mypy_path = "src"
```

Use the same virtual environment for installation, execution, testing, and type checking. Passing tests and static analysis checks do not guarantee the absence of untested defects.

## Known Limitations

The application is a learning project. The following limitations matter when interpreting reports or reusing the model.

### 1. Floating-Point Monetary Precision

Expense amounts and calculations use Python's `float` type. Binary floating-point arithmetic can produce rounding inaccuracies, even when working with decimal monetary values.

**Planned improvement:** Define monetary precision and rounding requirements, then use `Decimal` or integer cents for calculations.

### 2. Extreme Numeric Values

Individual amounts are checked for finite values, but accumulated totals are not independently validated against overflow. Extremely large valid inputs may produce infinite aggregate results.

**Planned improvement:** Establish supported monetary limits and validate aggregate calculations.

### 3. Malformed CSV Quoting

The CSV parser uses permissive parsing behavior and may accept certain malformed quoted fields.

**Planned improvement:** Enable strict CSV parsing to reject malformed quoting that the current parser accepts.

### 4. Untrusted Text in Reports

Expense descriptions and categories may contain embedded newline or control characters. These values can interfere with report formatting or make the output misleading.

**Planned improvement:** Escape or restrict control characters when rendering text reports.

### 5. Model-Level Validation

The `ExpenseEntry` class relies on the CSV loader to validate incoming data. Objects created directly outside the CSV workflow are not guaranteed to satisfy the same validation rules.

**Planned improvement:** Consider enforcing data invariants at object construction if the model is reused by other application components.

## Technologies and Concepts Used

- Python 3 and its standard library
- Object-oriented programming (OOP)
- Modular software design
- Python packaging with a `src/` layout and `pyproject.toml`
- Editable installation with `pip`
- Module execution with `python -m`
- Command-line argument parsing with `argparse`
- CSV processing and atomic report publication
- Dictionaries and data aggregation
- Exception handling and input validation
- Type hints and mypy static type checking
- Pytest and parameterized testing
- Fixtures and temporary test files
- Mocking, timestamp testing, and subprocess integration tests
- Test-driven development (TDD)
- AI-assisted code review
- Git version control

## Project Purpose

This project was developed as a practical Python software engineering exercise. Its objectives are to build a functional expense-processing application, separate responsibilities into reusable modules, implement defensive input validation, and develop automated testing and packaging skills.

During development, automated tests were used to verify business logic, validate CSV inputs, and reproduce and correct a confirmed surplus-field validation defect. Day 23 added the packaged `src/` layout, editable installation, package-based execution, and expanded automated verification. Day 24 added a non-interactive CLI, input-file protection, atomic report publication, and subprocess tests for the command-line workflow.

The project demonstrates the progression from writing functional code to testing, packaging, reviewing, and improving its reliability. Further hardening is required before using the application for production financial reporting.
