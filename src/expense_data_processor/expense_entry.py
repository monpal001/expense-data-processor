import sys, math, argparse, os
from . import expense_report, expense_csv
from datetime import datetime

os.path.exists
os.stat

parser = argparse.ArgumentParser(
    description="Process business expenses from a CSV file and generate a detailed report."
)

parser.add_argument(
    "--input",
    required=True,
    help="Path to the CSV file containing the expenses."
)

parser.add_argument(
    "--output",
    required=True,
    help="Path where the generated expense report will be saved."
)

parser.add_argument(
    "--threshold",
    type=float,
    default=200.0,
    help="Expense threshold in MAD (default: 200.0). Must be a non-negative, finite number."
)

parser.add_argument(
    "--overwrite",
    action="store_true",
    help="Allow replacing an existing output report (default: disabled)."
)

def main() -> None:
    args = parser.parse_args()
    try:
        if os.path.samefile(args.input, args.output):
            print("Input and output paths refer to the same file. Refusing to overwrite the source CSV.", file=sys.stderr)
            sys.exit(1)
    except FileNotFoundError:
        try:
            os.stat(args.input)
        except FileNotFoundError:
            print(f"Input CSV file '{args.input}' does not exist.", file=sys.stderr)
            sys.exit(1)
        except PermissionError:
            print(f"Permission denied while accessing input file '{args.input}'.", file=sys.stderr)
            sys.exit(1)
        except OSError as e:
            print(f"Unable to inspect input file '{args.input}': {e}", file=sys.stderr)
            sys.exit(1)
    except OSError as exc:
        print(f"Unable to verify input and output file identity: {exc}", file=sys.stderr)
        sys.exit(1)

    if os.path.exists(args.output) and not args.overwrite:
        print(f"Output report '{args.output}' already exists. Use --overwrite to replace it.", file=sys.stderr)
        sys.exit(1)


    threshold = args.threshold
    if threshold < 0:
        parser.error("Invalid threshold. Please enter a non-negative amount (0 or greater).")
    elif not math.isfinite(threshold):
        parser.error("Invalid threshold: must be a finite, non-negative number.")

    try:
        entries = expense_csv.csv_instances(args.input)
    except expense_csv.CSVValidationError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: {args.input} was not found. Please ensure the file exists in the correct directory and try again.", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        print(f"Error: Unable to read the CSV file '{args.input}': {e}", file=sys.stderr)
        sys.exit(1)
     
    generated_at = datetime.now()

    try:
        expense_report.report_write(args.output, generated_at, entries, threshold, overwrite=args.overwrite)
    except expense_report.ReportWriteError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()   