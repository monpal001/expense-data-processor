import pytest
from expense_data_processor import expense_entry
from expense_data_processor.expense_report import total_expenses, categories_totals, reimbursable_total, threshold_filter, report_write
from expense_data_processor.expense_model import ExpenseEntry
from datetime import datetime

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

@pytest.fixture
def test_data(tmp_path):
    entries =[
                ExpenseEntry('Spotify',40,'Subscription',False), 
                ExpenseEntry('Taxi',65,'Transport',True), 
                ExpenseEntry('Groceries',230,'Food',False)
            ] 
    file = "expense_report.txt" 
    threshold =200.00
    d= tmp_path / "sub"
    d.mkdir()
    file = d / file
    report_write(file, datetime(2026, 11, 13, 14, 30, 45), entries, threshold)
    lines = file.read_text(encoding="utf-8").splitlines()
    return lines[1]

def test_report_contains_timestamp(test_data):
    assert test_data.startswith("Generated on: ")

def test_report_timestamp_format(test_data):
    time = test_data.removeprefix("Generated on: ")
    parse = datetime.strptime(time, "%Y-%m-%d %H:%M:%S")
    parsed = datetime.strftime(parse, "%Y-%m-%d %H:%M:%S")

    assert time == parsed

def test_report_uses_supplied_timestamp(test_data):
    assert test_data == "Generated on: 2026-11-13 14:30:45"

from unittest.mock import patch

def test_mock_main():
    with(
        patch('expense_data_processor.expense_entry.expense_csv.csv_instances') as mock_instances,
        patch('builtins.input', return_value='200') as mock_input,
        patch('expense_data_processor.expense_entry.datetime') as mock_datetime,
        patch('expense_data_processor.expense_entry.expense_report.report_write') as mock_report
    ):
        expected_entries = [
                ExpenseEntry('Spotify',40,'Subscription',False), 
                ExpenseEntry('Taxi',65,'Transport',True), 
                ExpenseEntry('Groceries',230,'Food',False)
            ]

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        expected_threshold = 200.0

        mock_instances.return_value = expected_entries
        mock_datetime.now.return_value = expected_datetime
        mock_input.return_value = str(expected_threshold)

        expense_entry.main()
        
        mock_report.assert_called_once_with("expense_report.txt", expected_datetime, expected_entries, expected_threshold)

        mock_instances.assert_called_once_with("expenses.csv")

        mock_datetime.now.assert_called_once_with()

def test_main_csv_validation_error(capsys):
    with(
        patch('expense_data_processor.expense_entry.expense_csv.csv_instances') as mock_instances, 
        patch('expense_data_processor.expense_entry.expense_report.report_write') as mock_report
    ):
        mock_instances.side_effect = expense_entry.expense_csv.CSVValidationError(
            "The CSV file contains no expense records. Please add at least one valid expense and try again."
        )

        with pytest.raises(SystemExit) as exc_info:
            expense_entry.main()

        captured = capsys.readouterr()

        assert exc_info.value.code == 1
        assert captured.out == "Error: The CSV file contains no expense records. Please add at least one valid expense and try again.\n"
        mock_report.assert_not_called()

def test_main_csv_file_not_found(capsys):
    with( 
        patch('expense_data_processor.expense_entry.expense_csv.csv_instances') as mock_instances,
        patch('expense_data_processor.expense_entry.expense_report.report_write') as mock_report
    ):
        mock_instances.side_effect = FileNotFoundError

        with pytest.raises(SystemExit) as exc_info:
            expense_entry.main()

        captured = capsys.readouterr()

        assert exc_info.value.code == 1
        assert captured.out.strip() == "expenses.csv was not found. Please ensure the file exists in the correct directory and try again."
        mock_report.assert_not_called()