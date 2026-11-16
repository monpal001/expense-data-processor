from .expense_model import ExpenseEntry 

def total_expenses(expenses: list[ExpenseEntry]) -> float:
    total_expenses: float = 0
    for item in expenses:
        total_expenses += item.amount
    return total_expenses

def categories_totals(expenses: list[ExpenseEntry]) -> dict[str, float]:
    categories: dict[str, float] = {}
    for item in expenses:
        if item.category in categories:
            categories[item.category] += item.amount
        else:
            categories[item.category] = item.amount
    return categories

def reimbursable_total(expenses: list[ExpenseEntry]) -> tuple[float, float]:
    total_reimbursable: float = 0.0
    total_non_reimbursable: float = 0.0
    for item in expenses:
        if item.reimbursable is True:
            total_reimbursable += item.amount
        elif item.reimbursable is False:
            total_non_reimbursable += item.amount
    return (total_reimbursable, total_non_reimbursable)

def threshold_filter(expenses: list[ExpenseEntry], threshold: float) -> list[ExpenseEntry]:
    matches = []
    for item in expenses:
        if item.amount > threshold:
            matches.append(item)
    return matches

def report_write(file, generated_at, entries, threshold):
    with open(file, 'w', encoding='UTF-8') as output_file:
        
        output_file.write('            BUSINESS EXPENSE REPORT\n')
        output_file.write(f'Generated on: {generated_at.strftime("%Y-%m-%d %H:%M:%S")}\n\n')

        output_file.write('1. EXPENSE SUMMARY\n')
        output_file.write(f'The grand total is {total_expenses(entries):.2f} MAD\n\n')
        
        output_file.write('2. EXPENSES BY CATEGORY\n')
        output_file.write('The category totals:\n')
        for key, value in categories_totals(entries).items():
            output_file.write(f'{key}: {value:.2f} MAD\n')
        output_file.write('\n')

        output_file.write('3. EXPENSES ABOVE THRESHOLD\n')
        output_file.write(f'Selected Threshold: {threshold:.2f} MAD\n')
        matches =  threshold_filter(entries, threshold)
        if matches == []:
            output_file.write(f'No expenses found exceeding {threshold:.2f} MAD.\n')
        else:
            output_file.write(f'{"Description":<20} {"Amount (MAD)":>14}  {"Category":<15}\n')
            for i in range(len(matches)):
                output_file.write(f"{matches[i].description:<20} {matches[i].amount:>14.2f}  {matches[i].category:<15}\n")
        output_file.write('\n')

        
        (reimbursable, non_reimbursable) = reimbursable_total(entries)

        output_file.write('4. REIMBURSABLE EXPENSES SUMMARY\n')
        output_file.write(f'The total reimbursable expenses amount to {reimbursable:.2f} MAD.\n\n')

        output_file.write('5. NON-REIMBURSABLE EXPENSES SUMMARY\n')
        output_file.write(f'The total non-reimbursable expenses amount to {non_reimbursable:.2f} MAD.')