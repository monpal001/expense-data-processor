import pytest
from expense_data_processor import expense_entry
from expense_data_processor.expense_report import total_expenses, categories_totals, reimbursable_total, threshold_filter, report_write
from expense_data_processor.expense_model import ExpenseEntry
from datetime import datetime
from unittest.mock import patch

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

def test_failed_atomic_replacement(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    report_file = d / "report.txt"
    report_file.write_text("This a report for Today's expenses", encoding="utf-8")
    binary_data_report = report_file.read_bytes()
    entries_file = d / "expenses.csv"
    entries_file.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with entries_file.open(mode="a", encoding="utf-8") as p:
        p.write("Spotify,40,Subscription,False\n")
        p.write("Taxi,65,Transport,True\n")
        p.write("Groceries,230,Food,False\n")
    directory_content = list(d.iterdir())

    with patch("expense_data_processor.expense_entry.expense_report.os.replace") as mock_replace:
        mock_replace.side_effect = OSError("Permission denied")

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        with pytest.raises(expense_entry.expense_report.ReportWriteError) as excinfo:
            expense_entry.expense_report.report_write(str(report_file), expected_datetime, expense_entry.expense_csv.csv_instances(str(entries_file)), 200.0, overwrite=True)

        assert str(excinfo.value) == f"Failed to generate or save the expense report to '{str(report_file)}': Permission denied"
        assert binary_data_report == report_file.read_bytes()
        assert set(directory_content) == set(d.iterdir())
        mock_replace.assert_called_once()
        assert isinstance(excinfo.value.__cause__, OSError)

def test_synchronization_failure(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    report_file = d / "report.txt"
    report_file.write_text("This a report for Today's expenses", encoding="utf-8")
    binary_data_report = report_file.read_bytes()
    entries_file = d / "expenses.csv"
    entries_file.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with entries_file.open(mode="a", encoding="utf-8") as p:
        p.write("Spotify,40,Subscription,False\n")
        p.write("Taxi,65,Transport,True\n")
        p.write("Groceries,230,Food,False\n")
    directory_content = list(d.iterdir())

    with( 
        patch("expense_data_processor.expense_entry.expense_report.os.fsync") as mock_fsync,
        patch("expense_data_processor.expense_entry.expense_report.os.replace") as mock_replace
    ):
        mock_fsync.side_effect = OSError("Failed to synchronize report data")

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        with pytest.raises(expense_entry.expense_report.ReportWriteError) as excinfo:
            expense_entry.expense_report.report_write(str(report_file), expected_datetime, expense_entry.expense_csv.csv_instances(str(entries_file)), 200.0)

        assert str(excinfo.value) == f"Failed to generate or save the expense report to '{str(report_file)}': Failed to synchronize report data"
        assert binary_data_report == report_file.read_bytes()
        assert set(directory_content) == set(d.iterdir())
        mock_fsync.assert_called_once()
        mock_replace.assert_not_called()

def test_no_overwrite_atomic_collision(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_text(
        "description,amount,category,reimbursable\n"
        "Spotify,40,Subscription,False\n"
        "Taxi,65,Transport,True\n"
        "Groceries,230,Food,False\n", encoding="utf-8")
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data_output = output_file.read_bytes()
    directory_content = list(d.iterdir())

    with( 
        patch("expense_data_processor.expense_entry.expense_report.os.link") as mock_link,
        patch("expense_data_processor.expense_entry.expense_report.os.replace") as mock_replace
    ):
        mock_link.side_effect = FileExistsError(f"Output report '{output_file}' already exists. Use --overwrite to replace it.")

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        with pytest.raises(expense_entry.expense_report.ReportWriteError) as excinfo:
            expense_entry.expense_report.report_write(str(output_file), expected_datetime, expense_entry.expense_csv.csv_instances(str(input_file)), 200.0, overwrite=False)

        assert str(excinfo.value) == f"Output report '{output_file}' already exists. Use --overwrite to replace it."
        assert isinstance(excinfo.value.__cause__, FileExistsError)
        assert binary_data_output == output_file.read_bytes()
        assert set(directory_content) == set(d.iterdir())
        mock_link.assert_called_once()
        mock_replace.assert_not_called()

def test_no_overwrite_real_file_collision(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_text(
        "description,amount,category,reimbursable\n"
        "Spotify,40,Subscription,False\n"
        "Taxi,65,Transport,True\n"
        "Groceries,230,Food,False\n", encoding="utf-8")
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data_input = input_file.read_bytes()
    binary_data_output = output_file.read_bytes()
    directory_content = list(d.iterdir())

    expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

    with pytest.raises(expense_entry.expense_report.ReportWriteError) as excinfo:
        expense_entry.expense_report.report_write(str(output_file), expected_datetime, expense_entry.expense_csv.csv_instances(str(input_file)), 200.0, overwrite=False)

    assert isinstance(excinfo.value.__cause__, FileExistsError)
    assert binary_data_output == output_file.read_bytes()
    assert set(directory_content) == set(d.iterdir())
    assert binary_data_input == input_file.read_bytes()