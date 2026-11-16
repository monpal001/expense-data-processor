class ExpenseEntry:

    def __init__(self, description: str, amount: float, category: str, reimbursable: bool) -> None:
        self.description = description
        self.amount = amount
        self.category = category
        self.reimbursable = reimbursable