from expense_model import ExpenseEntry 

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