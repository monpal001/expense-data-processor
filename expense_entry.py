import csv, math, sys, expense_report, expense_csv
from expense_model import ExpenseEntry 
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

    with open('expense_report.txt', 'w', encoding='UTF-8') as output_file:
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        output_file.write('            BUSINESS EXPENSE REPORT\n')
        output_file.write(f'Generated on: {generated_at}\n\n')

        output_file.write('1. EXPENSE SUMMARY\n')
        output_file.write(f'The grand total is {expense_report.total_expenses(entries):.2f} MAD\n\n')
        
        output_file.write('2. EXPENSES BY CATEGORY\n')
        output_file.write('The category totals:\n')
        for key, value in expense_report.categories_totals(entries).items():
            output_file.write(f'{key}: {value:.2f} MAD\n')
        output_file.write('\n')

        output_file.write('3. EXPENSES ABOVE THRESHOLD\n')
        output_file.write(f'Selected Threshold: {threshold:.2f} MAD\n')
        matches =  expense_report.threshold_filter(entries, threshold)
        if matches == []:
            output_file.write(f'No expenses found exceeding {threshold:.2f} MAD.\n')
        else:
            output_file.write(f'{"Description":<20} {"Amount (MAD)":>14}  {"Category":<15}\n')
            for i in range(len(matches)):
                output_file.write(f"{matches[i].description:<20} {matches[i].amount:>14.2f}  {matches[i].category:<15}\n")
        output_file.write('\n')

        output_file.write('4. REIMBURSABLE EXPENSES SUMMARY\n')
        output_file.write(f'The total reimbursable expenses amount to {expense_report.reimbursable_total(entries)[0]:.2f} MAD.\n\n')

        output_file.write('5. NON-REIMBURSABLE EXPENSES SUMMARY\n')
        output_file.write(f'The total non-reimbursable expenses amount to {expense_report.reimbursable_total(entries)[1]:.2f} MAD.')

if __name__ == "__main__":
    main()