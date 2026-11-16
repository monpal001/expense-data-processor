import csv, math, sys 
from . import expense_report, expense_csv
from datetime import datetime

def main() -> None:
    try:
        entries = expense_csv.csv_instances("expenses.csv")
    except expense_csv.CSVValidationError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("expenses.csv was not found. Please ensure the file exists in the correct directory and try again.")
        sys.exit(1)

    try:       
        while True:
            try:
                threshold = float(input("Enter the expense threshold (MAD). Expenses exceeding this amount will be displayed:"))
                if threshold < 0:
                    print("Invalid threshold. Please enter a non-negative amount (0 or greater).")
                elif not math.isfinite(threshold):
                    print("Invalid threshold. Please enter a finite number.")
                else: 
                    break
            except ValueError:
                print("Invalid input. Please enter a number.")
    except EOFError:
        print("Error: Input stream closed before a valid expense threshold was provided. Report generation has been cancelled.")
        sys.exit(1)

    generated_at = datetime.now()

    expense_report.report_write('expense_report.txt', generated_at, entries, threshold)

if __name__ == "__main__":
    main()   