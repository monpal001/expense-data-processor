import pytest, tempfile, os
from expense_data_processor import expense_entry
from expense_data_processor.expense_report import total_expenses, categories_totals, reimbursable_total, threshold_filter, report_write, ReportWriteError
from expense_data_processor.expense_model import ExpenseEntry
from datetime import datetime
from unittest.mock import patch
from pathlib import Path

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

@pytest.mark.parametrize(
        "expenses,expected_category", 
        [
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Bus Ticket',15,'Transport',True),
                    ExpenseEntry('Fuel',350,'Transport',True)
                ], {'Transport': 430}
            ),
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Groceries',230,'Food',False),
                    ExpenseEntry('Spotify',40,'Subscription',False)
                ], {'Transport': 65, 'Food': 230, 'Subscription': 40}
            ),
            (
                [], {}
            ),
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Spotify',40,'Subscription',False),
                    ExpenseEntry('Bus Ticket',15,'Transport',True),
                    ExpenseEntry('ChatGPT',200,'Subscription',False),
                    ExpenseEntry('Groceries',230,'Food',False)
                ], {'Transport': 80, 'Subscription': 240, 'Food': 230}
            )
        ], 
        ids = [
            "same-category",
            "different-categories",
            "empty-list",
            "mixed-repeated-categories"
        ]
    )

def test_categories_totals(expenses, expected_category):
    assert categories_totals(expenses) == expected_category

@pytest.mark.parametrize(
        "expenses,expected", 
        [
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Bus Ticket',15,'Transport',True),
                    ExpenseEntry('ChatGPT',240,'Subscription',True)
                ], (320.0, 0.0)
            ),
            (
                [
                    ExpenseEntry('Spotify',40,'Subscription',False),
                    ExpenseEntry('ChatGPT',200,'Subscription',False),
                    ExpenseEntry('Groceries',230,'Food',False)
                ], (0.0, 470.0)
            ),
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Spotify',40,'Subscription',False),
                    ExpenseEntry('Bus Ticket',15,'Transport',True),
                    ExpenseEntry('ChatGPT',200,'Subscription',False)
                ], (80.0, 240.0)
            ),
            (
                [], (0.0, 0.0)
            ),
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),        
                    ExpenseEntry('Spotify',40,'Subscription',False),
                    ExpenseEntry('Bus Ticket',15,'Transport',True),  
                    ExpenseEntry('ChatGPT',200,'Subscription',False),
                    ExpenseEntry('Groceries',0,'Food',False),        
                    ExpenseEntry('Fuel',0,'Transport',True)         
                ], (80.0, 240.0)
            )
        ],
        ids = [
            "all-reimbursable",
            "all-non-reimbursable",
            "mixed-expenses",
            "empty-list",
            "zero-value-expenses"
        ]
    )

def test_reimbursable_total(expenses, expected):
    assert reimbursable_total(expenses) == expected

@pytest.mark.parametrize(
        "expenses,threshold,expected", 
        [
            (
                [
                    (expense1 := ExpenseEntry('ChatGPT',240,'Subscription',False)),
                    (expense2 := ExpenseEntry('Groceries',230,'Food',False)),
                    (expense3 := ExpenseEntry('Fuel',260,'Transport',True))
                ], 0.0, [expense1, expense2, expense3]
            ),
            (
                [
                    ExpenseEntry('Taxi',65,'Transport',True),
                    ExpenseEntry('Spotify',40,'Subscription',False),
                    ExpenseEntry('Bus Ticket',15,'Transport',True)
                ], 200.0, []
            ),
            (
                [
                    ExpenseEntry('ChatGPT',0,'Subscription',False),
                    (expense2 := ExpenseEntry('Groceries',230,'Food',False)),
                    (expense3 := ExpenseEntry('Fuel',260,'Transport',True)) 
                ], 0.0, [expense2, expense3]
            ),
            (
                [
                    (expense1 := ExpenseEntry('Groceries',230,'Food',False)),
                    ExpenseEntry('Taxi',65,'Transport',True),
                    (expense3 := ExpenseEntry('Fuel',260,'Transport',True)),
                    ExpenseEntry('Spotify',40,'Subscription',False)
                ], 200.0, [expense1, expense3]
            ),
            (
                [], 200.0, []
            )
        ], 
        ids = [
            "all-above-threshold",
            "all-below-threshold",
            "threshold-equality-boundary",
            "mixed-threshold",
            "empty-list"
        ]
    )

def test_threshold_filter(expenses, threshold, expected):
    assert threshold_filter(expenses, threshold) == expected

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

def test_report_write_empty_matches(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    output_file = d / "output_file.txt"
    threshold = 400
    entries = [
        ExpenseEntry('Groceries',230,'Food',False),
        ExpenseEntry('Taxi',65,'Transport',True),
        ExpenseEntry('Fuel',260,'Transport',True)
    ]

    report_write(output_file, datetime(2026, 11, 13, 14, 30, 45), entries, threshold)

    assert output_file.exists()
    lines = output_file.read_text(encoding="utf-8").splitlines()
    assert "Selected Threshold: 400.00 MAD" in lines
    assert "No expenses found exceeding 400.00 MAD." in lines
    assert all("Amount (MAD)" not in line for line in lines)

def test_report_write_temporary_file_creation_failure(tmp_path, monkeypatch):
    d = tmp_path / "sub"
    d.mkdir()
    output_file = d / "output_file.txt"
    threshold = 400
    entries = [
        ExpenseEntry('Groceries',230,'Food',False),
        ExpenseEntry('Taxi',65,'Transport',True),
        ExpenseEntry('Fuel',260,'Transport',True)
    ]
    timestamp = datetime(2026, 11, 13, 14, 30, 45)

    def mock_error(*args, **kwargs):
        raise OSError("Simulated temporary file creation failure")

    with monkeypatch.context() as m:
        m.setattr(tempfile, "NamedTemporaryFile", mock_error)

        with pytest.raises(ReportWriteError) as exc_info:
            report_write(output_file, timestamp, entries, threshold)

    assert str(exc_info.value) == f"Failed to generate or save the expense report to '{output_file}': Simulated temporary file creation failure"
    assert isinstance(exc_info.value.__cause__, OSError)
    assert not output_file.exists()
    assert not any(d.iterdir())

def test_report_write_preserves_primary_error_on_cleanup_failure(tmp_path, monkeypatch):
    d = tmp_path / "sub"
    d.mkdir()
    output_file = d / "output_file.txt"
    threshold = 400
    entries = [
        ExpenseEntry('Groceries',230,'Food',False),
        ExpenseEntry('Taxi',65,'Transport',True),
        ExpenseEntry('Fuel',260,'Transport',True)
    ]
    timestamp = datetime(2026, 11, 13, 14, 30, 45)

    def mock_sync(*args, **kwargs):
        raise OSError("Simulated file synchronization failure")

    def mock_unlink(*args, **kwargs):
        raise OSError("Simulated temporary file cleanup failure")

    with monkeypatch.context() as m:
        m.setattr(os, "fsync", mock_sync)
        m.setattr(Path, "unlink", mock_unlink)

        with pytest.raises(ReportWriteError) as exc_info:
            report_write(output_file, timestamp, entries, threshold)

    assert str(exc_info.value) == f"Failed to generate or save the expense report to '{output_file}': Simulated file synchronization failure"
    assert isinstance(exc_info.value.__cause__, OSError)
    assert "Simulated file synchronization failure" in str(exc_info.value.__cause__)
    assert not output_file.exists()
    files = list(d.iterdir())
    assert len(files) == 1
    assert files[0].is_file()
    assert files[0] != output_file

def test_report_write_cleanup_failure_after_successful_publication(tmp_path, monkeypatch):
    d = tmp_path / "sub"
    d.mkdir()
    output_file = d / "output_file.txt"
    threshold = 400
    entries = [
        ExpenseEntry('Groceries',230,'Food',False),
        ExpenseEntry('Taxi',65,'Transport',True),
        ExpenseEntry('Fuel',260,'Transport',True)
    ]
    timestamp = datetime(2026, 11, 13, 14, 30, 45)

    def mock_unlink(*args, **kwargs):
        raise OSError("Simulated temporary file cleanup failure")

    with monkeypatch.context() as m:
        m.setattr(Path, "unlink", mock_unlink)

        with pytest.raises(ReportWriteError) as exc_info:
            report_write(output_file, timestamp, entries, threshold)

    files = list(d.iterdir())
    assert len(files) == 2
    for file in files:
        assert file.is_file()
        if file == output_file:
            pass
        else:
            temp_file = file

    assert str(exc_info.value) == f"Failed to clean up temporary report file '{temp_file}': Simulated temporary file cleanup failure"
    assert isinstance(exc_info.value.__cause__, OSError)
    lines = output_file.read_text(encoding="utf-8").splitlines()
    assert "The grand total is 555.00 MAD" in lines
    assert os.path.samefile(output_file, temp_file)