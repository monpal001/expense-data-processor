import pytest
from expense_report import total_expenses, categories_totals, reimbursable_total, threshold_filter
from expense_model import ExpenseEntry

@pytest.mark.parametrize(
        "expenses,expected_total", 
        [
            ([
                ExpenseEntry('Spotify',40,'Subscription',False), 
                ExpenseEntry('Taxi',65,'Transport',True), 
                ExpenseEntry('Groceries',230,'Food',False)
            ], 335),
            ([
                ExpenseEntry('Spotify',40,'Subscription',False)
            ], 40),
            ([], 0),
            ([
                ExpenseEntry('Spotify',40,'Subscription',False),
                ExpenseEntry('ChatGPT',0,'Subscription',True),
                ExpenseEntry('Taxi',65,'Transport',True),
                ExpenseEntry('Bus Ticket',0,'Transport',True),
                ExpenseEntry('Groceries',230,'Food',False)
            ], 335),
            ([
                ExpenseEntry('Spotify',40.1,'Subscription',False),
                ExpenseEntry('Taxi',65.2,'Transport',True)
            ], pytest.approx(105.3))
        ],
        ids = [
            "multiple_expenses",
            "single_expense",
            "empty_list_total",
            "zero_amount",
            "decimal_amounts"
        ]
    )

def test_total_expenses(expenses, expected_total):
    assert total_expenses(expenses) == expected_total

def test_multiple_expenses_same_category():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expense3 = ExpenseEntry('Fuel',350,'Transport',True)
    expenses = [expense1, expense2, expense3]

    assert categories_totals(expenses) == {'Transport': 430}

def test_expenses_different_categories():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Groceries',230,'Food',False)
    expense3 = ExpenseEntry('Spotify',40,'Subscription',False)
    expenses = [expense1, expense2, expense3]

    assert categories_totals(expenses) == {'Transport': 65, 'Food': 230, 'Subscription': 40}

def test_empty_list_category():
    expenses = []

    assert categories_totals(expenses) == {}

def test_mixed_categories_repeated_entries():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Spotify',40,'Subscription',False)
    expense3 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expense4 = ExpenseEntry('ChatGPT',200,'Subscription',False)
    expense5 = ExpenseEntry('Groceries',230,'Food',False)
    expenses = [expense1, expense2, expense3, expense4, expense5]

    assert categories_totals(expenses) == {'Transport': 80, 'Subscription': 240, 'Food': 230}

def test_expenses_reimbursable():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expense3 = ExpenseEntry('ChatGPT',240,'Subscription',True)
    expenses = [expense1, expense2, expense3]

    assert reimbursable_total(expenses) == (320.0, 0.0)

def test_expenses_non_reimbursable():
    expense1 = ExpenseEntry('Spotify',40,'Subscription',False)
    expense2 = ExpenseEntry('ChatGPT',200,'Subscription',False)
    expense3 = ExpenseEntry('Groceries',230,'Food',False)
    expenses = [expense1, expense2, expense3]

    assert reimbursable_total(expenses) == (0.0, 470.0)

def test_mixed_expenses():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Spotify',40,'Subscription',False)
    expense3 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expense4 = ExpenseEntry('ChatGPT',200,'Subscription',False)
    expenses = [expense1, expense2, expense3, expense4]

    assert reimbursable_total(expenses) == (80.0, 240.0)

def test_empty_list_reimbursable():
    expenses = []

    assert reimbursable_total(expenses) == (0.0, 0.0)

def test_zero_value_expense():
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Spotify',40,'Subscription',False)
    expense3 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expense4 = ExpenseEntry('ChatGPT',200,'Subscription',False)
    expense5 = ExpenseEntry('Groceries',0,'Food',False)
    expense6 = ExpenseEntry('Fuel',0,'Transport',True)
    expenses = [expense1, expense2, expense3, expense4, expense5, expense6]

    assert reimbursable_total(expenses) == (80.0, 240.0)

def test_above_threshold():
    threshold = 0.0
    expense1 = ExpenseEntry('ChatGPT',240,'Subscription',False)
    expense2 = ExpenseEntry('Groceries',230,'Food',False)
    expense3 = ExpenseEntry('Fuel',260,'Transport',True)
    expenses = [expense1, expense2, expense3]

    assert threshold_filter(expenses, threshold) == expenses

def test_below_threshold():
    threshold = 200.0
    expense1 = ExpenseEntry('Taxi',65,'Transport',True)
    expense2 = ExpenseEntry('Spotify',40,'Subscription',False)
    expense3 = ExpenseEntry('Bus Ticket',15,'Transport',True)
    expenses = [expense1, expense2, expense3]

    assert threshold_filter(expenses, threshold) == []

def test_equal_threshold():
    threshold = 0.0
    expense1 = ExpenseEntry('ChatGPT',0,'Subscription',False)
    expense2 = ExpenseEntry('Groceries',230,'Food',False)
    expense3 = ExpenseEntry('Fuel',260,'Transport',True)
    expenses = [expense1, expense2, expense3]

    assert threshold_filter(expenses, threshold) == [expense2, expense3]

def test_mixed_threshold():
    threshold = 200.0
    expense1 = ExpenseEntry('Groceries',230,'Food',False)
    expense2 = ExpenseEntry('Taxi',65,'Transport',True)
    expense3 = ExpenseEntry('Fuel',260,'Transport',True)
    expense4 = ExpenseEntry('Spotify',40,'Subscription',False)
    expenses = [expense1, expense2, expense3, expense4]

    assert threshold_filter(expenses, threshold) == [expense1, expense3]

def test_empty_list_threshold():
    threshold = 200.0
    expenses = []

    assert threshold_filter(expenses, threshold) == []