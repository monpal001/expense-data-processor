# Expense Data Processor

A Python application that reads business expenses from a CSV file, validates expense records, calculates financial summaries, and generates a formatted text report.

The project demonstrates Python fundamentals, object-oriented programming, modular application design, input validation, automated testing, and Python packaging.

**Last updated:** November 28, 2026 — Day 25 Bash automation and operational logging.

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
- Run the same Python application through a Bash wrapper that selects the project interpreter and appends diagnostics and outcomes to a project log.

## Requirements

- Python 3 (the documented development environment used Python 3.12.10).
- `pip` for installation.
- `pytest` and `mypy` for development and verification.

The application has no third-party runtime dependencies. It uses Python's standard library, including `argparse`, `csv`, `math`, `datetime`, and `os`. Build and development tools are separate from runtime dependencies.

The optional shell wrapper requires Bash, the standard Unix utilities `dirname`, `date`, and `tee`, and an executable Python interpreter at `.venv/bin/python` beside the script. Install the package in that environment using the installation steps below. The wrapper must be able to create or append to `expense_errors.log` in the project directory. ShellCheck is a development tool for checking the wrapper.

## Project Structure

The application uses a `src/` package layout. Key files and directories are:

```text
day20_expense_data_processor/
├── pyproject.toml
├── run_expense_report.sh       # Bash entry point
├── .venv/bin/python           # Local interpreter created during setup
├── expense_errors.log         # Operational log created when needed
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
| `run_expense_report.sh` | Locates the project interpreter, checks arguments and paths, runs Python, and logs the outcome |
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

### Python CLI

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

### Day 25 Bash Wrapper

From the project root, use `./run_expense_report.sh INPUT.csv OUTPUT.txt [THRESHOLD] [--overwrite]`. Supply two to four arguments. The input and output paths must be nonempty. Give the threshold as a positional value in MAD. Python checks that it is numeric, finite, and at least zero. If supplied, `--overwrite` must be last.

| To generate a report | Command |
|---|---|
| Use the default threshold of 200 MAD | `./run_expense_report.sh expenses.csv report.txt` |
| Use a threshold of 240 MAD and write a new report | `./run_expense_report.sh expenses.csv report-240.txt 240` |
| Replace the first report using the default threshold | `./run_expense_report.sh expenses.csv report.txt --overwrite` |
| Replace the first report using a custom threshold | `./run_expense_report.sh expenses.csv report.txt 240 --overwrite` |

The wrapper locates its own directory and invokes that directory's `.venv/bin/python` directly. Once the package is installed there, you can run the wrapper without activating the environment. Relative input and output paths resolve from your current directory. For example, from a directory containing `November expenses.csv`, substitute the actual path to your project below.

```bash
"/path/to/day20_expense_data_processor/run_expense_report.sh" "November expenses.csv" "November report.txt"
```

### Operational Logging

Every run that reaches Python opens `expense_errors.log` beside the wrapper in append mode. The wrapper sends Python's stdout and stderr to that file. After Python exits, the wrapper records its status, appends a timestamped outcome, and closes the log descriptor. A logged success is also printed to stdout. A logged failure is summarized on stderr with the Python exit code. To diagnose a failed run, read the lines immediately before its failure summary.

```bash
# Run from the project root, including after a run started elsewhere.
tail -n 20 expense_errors.log
```

Outcome entries use the wrapper's start time, including the local UTC offset. The following lines illustrate the format.

```text
2026-11-28 10:15:00 +0100: Success
2026-11-28 10:17:00 +0100:Failure, exit code: 2
```

The wrapper checks the interpreter, resolves paths, and checks for log collisions before writing to the log. Failures at those stages go to stderr. A wrapper argument error goes to stderr and is also appended to the log if writable. If the log cannot be opened before Python starts, the wrapper reports the error on stderr and stops.

### Filesystem Safeguards

- Before opening the log, the wrapper resolves the input, output, and log paths with Python's `os.path.realpath()`. It checks existing file identity with Bash's `-ef` to catch hard links, and compares resolved names case-insensitively to catch equivalent paths even before a file exists. This protects the CSV from log appends and the log from report replacement, including through symbolic links.
- Python checks whether the report and CSV refer to the same file and enforces the overwrite policy during publication. `--overwrite` authorizes replacing an existing report only. The [report generation details](#report-generation) describe how the completed file is published.

### Wrapper Exit Statuses

| Status | When it occurs | What to check |
|---|---|---|
| `0` | Python generated the report and the wrapper wrote the success entry. | The output path contains the completed report. |
| `1` | Wrapper setup, path protection, positional argument validation, or opening the log failed. | Read stderr. Python did not start the expense-processing workflow. |
| `1` | Python reported an application failure, such as a missing CSV or an existing report without overwrite permission. | Read the Python diagnostic in the operational log. |
| `2` | Python rejected a CLI argument, such as a nonnumeric threshold. | Read the argument diagnostic in the log and correct the value. |
| `1` after Python succeeded | The report was generated, but writing the final success entry failed. | Read stderr and inspect the output before retrying. The report has already been published. |

If Python exits unsuccessfully, the wrapper preserves its original nonzero status even if the final log write also fails. In that case stderr reports both failures, and the log may contain Python's diagnostic without a final outcome entry.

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

### Day 25 Verification Results

| Check | Recorded result |
|---|---|
| Manual shell regression checks | 29 of 29 passed |
| Python tests · `python -m pytest -q` | 66 passed in 2.48s |
| Python type checking · `python -m mypy src` | Success: no issues found in 5 source files |
| ShellCheck 0.11.0 · `shellcheck run_expense_report.sh` | Clean, zero diagnostics |
| Native Bash syntax · `/bin/bash -n run_expense_report.sh` | Clean, exit status 0 |

The manual checks covered argument handling, filesystem collisions, running from another directory, quoted paths containing spaces, and preservation of log history. Fault-injection checks on a temporary copy of the wrapper forced the final log write to fail after Python exited. The observed wrapper statuses were `1` after a successful report, `1` after an application failure, and `2` after a Python argument error.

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

### 6. Shell Environment and File Locations

The wrapper assumes a Unix-style `.venv/bin/python` and a writable log beside the script. The Windows PowerShell setup above supports the direct Python CLI. Invoke the wrapper at its actual project path. A symbolic link to the script in another directory can make the wrapper look for its environment and log beside that link.

### 7. Filesystem Checks and Shared Logging

The log-name check treats case-only differences as collisions, even on case-sensitive filesystems. The checks happen before the log is opened and cannot prevent another process from changing a path in between. The wrapper appends to one log without rotation or locking. The file can grow over time, and concurrent runs can interleave diagnostics and outcome entries.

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
- Bash functions, argument arrays, append redirection, file descriptor cleanup, and exit-status handling

## Project Purpose

This project was developed as a practical Python software engineering exercise. Its objectives are to build a functional expense-processing application, separate responsibilities into reusable modules, implement defensive input validation, and develop automated testing and packaging skills.

During development, automated tests were used to verify business logic, validate CSV inputs, and reproduce and correct a confirmed surplus-field validation defect. Day 23 added the packaged `src/` layout, editable installation, package-based execution, and expanded automated verification. Day 24 added a non-interactive CLI, input-file protection, atomic report publication, and subprocess tests for the command-line workflow.

Day 25 added a Bash entry point for repeatable runs. Its functions handle interpreter discovery, path checks, argument validation, Python execution, and logging. Python continues to own CSV validation, calculations, and report publication.

The project demonstrates the progression from writing functional code to testing, packaging, reviewing, and improving its reliability. Further hardening is required before using the application for production financial reporting.
