import csv, math, sys
from datetime import datetime

class ExpenseEntry:

    def __init__(self, description, amount, category):
        self.description = description
        self.amount = amount
        self.category = category
try:
    with open('expenses.csv', 'r', encoding='UTF-8') as input_file:
        file_dict_reader = csv.DictReader(input_file)
        expenses = list(file_dict_reader)
except FileNotFoundError:
    print("Error: 'expenses.csv' was not found. Please ensure the file exists in the correct directory and try again.")
    sys.exit(1)

if expenses == []:
    print("Error: The CSV file contains no expense records. Please add at least one valid expense and try again.")
    sys.exit(1)

total_expenses = 0
for i in range(len(expenses)):
    expenses[i] = ExpenseEntry(
        expenses[i]['description'], 
        expenses[i]['amount'], 
        expenses[i]['category']
        )
    
    if expenses[i].description is None or expenses[i].description.strip() == "":
        print(f"Error: Missing or empty description in CSV row {i + 2}. Please provide a valid description and try again.")
        sys.exit(1)

    if expenses[i].category is None or expenses[i].category.strip() == "":
            print(f"Error: Missing or empty category in CSV row {i + 2}. Please provide a valid category and try again.")
            sys.exit(1)

    if expenses[i].amount is None or expenses[i].amount.strip() == "":
        print(f"Error: Missing or empty amount in CSV row {i + 2}. Please provide a valid amount and try again.")
        sys.exit(1)
    
    try:
        expenses[i].amount = float(expenses[i].amount)
        if expenses[i].amount < 0:
            print(f"Error: Negative amount '{expenses[i].amount}' for expense '{expenses[i].description}' in CSV row {i + 2}. Please enter a non-negative amount and try again.")
            sys.exit(1)
        elif not math.isfinite(expenses[i].amount):
            print(f"Error: Non-finite amount '{expenses[i].amount}' for expense '{expenses[i].description}' in CSV row {i + 2}. Please provide a finite numeric amount and try again.")
            sys.exit(1)
    except ValueError:
        print(f"Error: Invalid amount '{expenses[i].amount}' for expense '{expenses[i].description}'. Please correct the CSV file and try again.")
        sys.exit(1)
    total_expenses += expenses[i].amount

categories = {}
for i in range(len(expenses)):
    if expenses[i].category in categories:
        categories[expenses[i].category] += expenses[i].amount
    else:
        categories[expenses[i].category] = expenses[i].amount
    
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

with open('expense_report.txt', 'w', encoding='UTF-8') as output_file:
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    output_file.write('            BUSINESS EXPENSE REPORT\n')
    output_file.write(f'Generated on: {generated_at}\n\n')

    output_file.write('1. EXPENSE SUMMARY\n')
    output_file.write(f'The grand total is {total_expenses:.2f} MAD\n\n')
    
    output_file.write('2. EXPENSES BY CATEGORY\n')
    output_file.write('The category totals:\n')
    for key, value in categories.items():
        output_file.write(f'{key}: {value:.2f} MAD\n')
    output_file.write('\n')

    output_file.write('3. EXPENSES ABOVE THRESHOLD\n')
    output_file.write(f'Selected Threshold: {threshold:.2f} MAD\n') 
    match_found = 0
    heading_written = 0
    for i in range(len(expenses)):
        if expenses[i].amount > threshold:
            if heading_written == 0:
                output_file.write(f'{"Description":<20} {"Amount (MAD)":>14}  {"Category":<15}\n')
                heading_written = 1
            output_file.write(f"{expenses[i].description:<20} {expenses[i].amount:>14.2f}  {expenses[i].category:<15}\n")
            match_found = 1
    if match_found == 0:
        output_file.write(f'No expenses found exceeding {threshold:.2f} MAD.\n')