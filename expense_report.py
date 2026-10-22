from expense_model import ExpenseEntry 

def total_expenses(expenses: list[ExpenseEntry]) -> float:
    total_expenses: float = 0
    for i in range(len(expenses)):
        total_expenses += expenses[i].amount
    return total_expenses

def categories_totals(expenses: list[ExpenseEntry]) -> dict[str, float]:
    categories: dict[str, float] = {}
    for i in range(len(expenses)):
        if expenses[i].category in categories:
            categories[expenses[i].category] += expenses[i].amount
        else:
            categories[expenses[i].category] = expenses[i].amount
    return categories

def reimbursable_total(expenses: list[ExpenseEntry]) -> float:
    total_reimbursable: float = 0
    for i in range(len(expenses)):
        if expenses[i].reimbursable is True:
            total_reimbursable += expenses[i].amount
    return total_reimbursable

def threshold_filter(expenses: list[ExpenseEntry], threshold: float) -> list[ExpenseEntry]:
    matches = []
    for i in range(len(expenses)):
        if expenses[i].amount > threshold:
            matches.append(expenses[i])
    return matches