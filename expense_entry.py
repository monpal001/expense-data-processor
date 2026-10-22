import csv, math, sys, expense_report
from expense_model import ExpenseEntry 
from datetime import datetime

def main() -> None:
    try:
        with open('expenses.csv', 'r', encoding='UTF-8') as input_file:
            file_dict_reader = csv.DictReader(input_file)
            headers = file_dict_reader.fieldnames
            if headers is None:
                print("Error: 'expenses.csv' is empty or missing its header row. Please add the required column headers and try again.")
                sys.exit(1)
            else:
                if 'description' not in headers:
                    print("Error: Missing required column 'description' in expenses.csv. Please add the column to the CSV header and try again.")
                    sys.exit(1)
                if 'amount' not in headers:
                    print("Error: Missing required column 'amount' in expenses.csv. Please add the column to the CSV header and try again.")
                    sys.exit(1)
                if 'category' not in headers:
                    print("Error: Missing required column 'category' in expenses.csv. Please add the column to the CSV header and try again.")
                    sys.exit(1)
                if 'reimbursable' not in headers:
                    print("Error: Missing required column 'reimbursable' in expenses.csv. Please add the column to the CSV header and try again.")
                    sys.exit(1)
            seen_headers: set[str] = set()
            for i in range(len(headers)):
                if headers[i] in seen_headers:
                    print(f"Error: Duplicate column '{headers[i]}' found in expenses.csv. Each column header must be unique. Please correct the CSV header and try again.")
                    sys.exit(1)
                seen_headers.add(headers[i])
            expenses = list(file_dict_reader)
    except FileNotFoundError:
        print("Error: 'expenses.csv' was not found. Please ensure the file exists in the correct directory and try again.")
        sys.exit(1)

    if expenses == []:
        print("Error: The CSV file contains no expense records. Please add at least one valid expense and try again.")
        sys.exit(1)

    entries: list[ExpenseEntry] = []

    for i in range(len(expenses)):
        if expenses[i]['description'] is None or expenses[i]['description'].strip() == "":
            print(f"Error: Missing or empty description in CSV row {i + 2}. Please provide a valid description and try again.")
            sys.exit(1)

        if expenses[i]['category'] is None or expenses[i]['category'].strip() == "":
                print(f"Error: Missing or empty category in CSV row {i + 2}. Please provide a valid category and try again.")
                sys.exit(1)

        if expenses[i]['amount'] is None or expenses[i]['amount'].strip() == "":
            print(f"Error: Missing or empty amount in CSV row {i + 2}. Please provide a valid amount and try again.")
            sys.exit(1)

        if expenses[i]['reimbursable'] is None or expenses[i]['reimbursable'].strip() == "":
            print(f"Error: Missing or empty reimbursable in CSV row {i + 2}. Please provide a valid reimbursable and try again.")
            sys.exit(1)

        if expenses[i]['reimbursable'].strip().title() == "True":
            reimbursable = True
        elif expenses[i]['reimbursable'].strip().title() == "False":
            reimbursable = False
        else:
            print(f"Error: Invalid reimbursable value '{expenses[i]['reimbursable']}' in CSV row {i + 2}. Expected 'True' or 'False' (case-insensitive). Please correct the CSV file and try again.")
            sys.exit(1)

        try:
            amount = float(expenses[i]['amount'])
            if amount < 0:
                print(f"Error: Negative amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}' in CSV row {i + 2}. Please enter a non-negative amount and try again.")
                sys.exit(1)
            elif not math.isfinite(amount):
                print(f"Error: Non-finite amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}' in CSV row {i + 2}. Please provide a finite numeric amount and try again.")
                sys.exit(1)
        except ValueError:
            print(f"Error: Invalid amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}'. Please correct the CSV file and try again.")
            sys.exit(1)

        description = expenses[i]['description'].strip()
        category = expenses[i]['category'].strip()

        entries.append(ExpenseEntry(
            description, 
            amount, 
            category, 
            reimbursable
            ))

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
        output_file.write(f'The total reimbursable expenses amount to {expense_report.reimbursable_total(entries):.2f} MAD.')

if __name__ == "__main__":
    main()