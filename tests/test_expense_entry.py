import pytest, sys, subprocess, os
from expense_data_processor import expense_entry
from expense_data_processor.expense_model import ExpenseEntry
from datetime import datetime
from unittest.mock import patch

def test_mock_main(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["/src/expense_data_processor/expense_entry.py", "--input", "expenses.csv", "--output", "report.txt", "--threshold", "400", "--overwrite"])

    with(
        patch('expense_data_processor.expense_entry.expense_csv.csv_instances') as mock_instances,
        patch('expense_data_processor.expense_entry.datetime') as mock_datetime,
        patch('expense_data_processor.expense_entry.expense_report.report_write') as mock_report
    ):
        expected_entries = [
                ExpenseEntry('Spotify',40,'Subscription',False), 
                ExpenseEntry('Taxi',65,'Transport',True), 
                ExpenseEntry('Groceries',230,'Food',False)
            ]

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        mock_instances.return_value = expected_entries
        mock_datetime.now.return_value = expected_datetime

        expected_threshold = 400.0

        expense_entry.main() 
        
        mock_report.assert_called_once_with("report.txt", expected_datetime, expected_entries, expected_threshold, overwrite=True)

        mock_instances.assert_called_once_with("expenses.csv")

        mock_datetime.now.assert_called_once_with()

def test_main_csv_validation_error(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["/src/expense_data_processor/expense_entry.py", "--input", "expenses.csv", "--output", "report.txt", "--threshold", "400", "--overwrite"])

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
        assert captured.err == "Error: The CSV file contains no expense records. Please add at least one valid expense and try again.\n"
        mock_report.assert_not_called()

def test_main_csv_file_not_found(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["/src/expense_data_processor/expense_entry.py", "--input", "expenses.csv", "--output", "report.txt", "--threshold", "400", "--overwrite"])

    with( 
        patch('expense_data_processor.expense_entry.expense_csv.csv_instances') as mock_instances,
        patch('expense_data_processor.expense_entry.expense_report.report_write') as mock_report
    ):
        mock_instances.side_effect = FileNotFoundError

        with pytest.raises(SystemExit) as exc_info:
            expense_entry.main()

        captured = capsys.readouterr()

        assert exc_info.value.code == 1
        assert captured.err == "Error: expenses.csv was not found. Please ensure the file exists in the correct directory and try again.\n"
        mock_report.assert_not_called()

def test_main_report_write_oserror(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["/src/expense_data_processor/expense_entry.py", "--input", "expenses.csv", "--output", "missing/report.txt", "--threshold", "400"])

    with(
        patch("expense_data_processor.expense_entry.expense_csv.csv_instances") as mock_instances,
        patch('expense_data_processor.expense_entry.datetime') as mock_datetime,
        patch("expense_data_processor.expense_entry.expense_report.report_write") as mock_report
    ):
        expected_entries = [
                ExpenseEntry('Spotify',40,'Subscription',False), 
                ExpenseEntry('Taxi',65,'Transport',True), 
                ExpenseEntry('Groceries',230,'Food',False)
            ]

        expected_datetime = datetime(2026, 11, 13, 14, 30, 45)

        mock_instances.return_value = expected_entries
        mock_datetime.now.return_value = expected_datetime

        expected_threshold = 400.0
        
        mock_report.side_effect = expense_entry.expense_report.ReportWriteError("Failed to generate or save the expense report to 'missing/report.txt': Permission denied")

        with pytest.raises(SystemExit) as excinfo:
            expense_entry.main()

        captured = capsys.readouterr()

        assert excinfo.value.code == 1
        assert captured.err == "Error: Failed to generate or save the expense report to 'missing/report.txt': Permission denied\n"
        mock_instances.assert_called_once_with("expenses.csv")
        mock_report.assert_called_once_with("missing/report.txt", expected_datetime, expected_entries, expected_threshold, overwrite=False)

def test_main_negative_threshold_error(capsys, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['/src/expense_data_processor/expense_entry.py', '--input', 'expenses.csv', '--output', 'missing/report.txt', '--threshold', '-27'])

    with(
        patch("expense_data_processor.expense_entry.expense_csv.csv_instances") as mock_instances,
        patch("expense_data_processor.expense_entry.expense_report.report_write") as mock_report
    ):
        with pytest.raises(SystemExit) as excinfo:
            expense_entry.main()

        captured = capsys.readouterr()

        assert excinfo.value.code == 2
        assert "Invalid threshold. Please enter a non-negative amount (0 or greater)." in captured.err 
        mock_instances.assert_not_called()
        mock_report.assert_not_called()

def test_main_missing_required_argument(capsys, monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['/src/expense_data_processor/expense_entry.py', '--output', 'missing/report.txt', '--threshold', '400'])

    with(
        patch("expense_data_processor.expense_entry.expense_csv.csv_instances") as mock_instances,
        patch("expense_data_processor.expense_entry.expense_report.report_write") as mock_report
    ):
        with pytest.raises(SystemExit) as excinfo:
            expense_entry.main()

        captured = capsys.readouterr()

        assert excinfo.value.code == 2
        assert "error: the following arguments are required: --input" in captured.err 
        mock_instances.assert_not_called()
        mock_report.assert_not_called()

def test_identical_input_output(tmp_path, monkeypatch, capsys):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    binary_data = p.read_bytes()

    monkeypatch.setattr(sys, 'argv', ['/src/expense_data_processor/expense_entry.py', '--input', str(p), '--output', str(p)])

    with pytest.raises(SystemExit) as excinfo:
        expense_entry.main()

    captured = capsys.readouterr()

    assert excinfo.value.code == 1
    assert captured.err == "Input and output paths refer to the same file. Refusing to overwrite the source CSV.\n"
    assert binary_data == p.read_bytes()

def test_output_hard_link_input(tmp_path, monkeypatch, capsys):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    hard_link = d / "hardlink.csv"
    hard_link.hardlink_to(p)

    monkeypatch.setattr(
        sys, 'argv', 
        [
            '/src/expense_data_processor/expense_entry.py', 
            '--input', str(p), 
            '--output', str(hard_link)
        ]
    )

    with pytest.raises(SystemExit) as excinfo:
        expense_entry.main()

    captured = capsys.readouterr()

    assert excinfo.value.code == 1 
    assert captured.err == "Input and output paths refer to the same file. Refusing to overwrite the source CSV.\n"
    assert p.read_text() == "description,amount,category,reimbursable\n"


def test_output_symbolic_link_input(tmp_path, monkeypatch, capsys):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    sym_link = d / "symlink.csv"
    sym_link.symlink_to(p)

    monkeypatch.setattr(
        sys, 'argv', 
        [
            '/src/expense_data_processor/expense_entry.py', 
            '--input', str(p), 
            '--output', str(sym_link)
        ]
    )

    with pytest.raises(SystemExit) as excinfo:
        expense_entry.main()

    captured = capsys.readouterr()

    assert excinfo.value.code == 1 
    assert captured.err == "Input and output paths refer to the same file. Refusing to overwrite the source CSV.\n"
    assert p.read_text() == "description,amount,category,reimbursable\n"


def test_output_nonexistent(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with input_file.open(mode="a", encoding="utf-8") as p:
        p.write("Spotify,40,Subscription,False\n")
        p.write("Taxi,65,Transport,True\n")
        p.write("Groceries,230,Food,False\n")
    binary_data = input_file.read_bytes()

    assert not output_file.exists()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file)
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    output = output_file.read_text()
    assert result.returncode == 0
    assert result.stderr == ""
    assert output_file.exists()
    assert "The grand total is 335.00 MAD" in output
    assert "Selected Threshold: 200.00 MAD" in output
    assert binary_data == input_file.read_bytes()


def test_input_nonexistent(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data = output_file.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file)
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    assert result.returncode == 1
    assert result.stderr == f"Input CSV file '{input_file}' does not exist.\n"
    assert binary_data == output_file.read_bytes()


def test_input_output_existing(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with input_file.open(mode="a", encoding="utf-8") as p:
        p.write("Spotify,40,Subscription,False\n")
        p.write("Taxi,65,Transport,True\n")
        p.write("Groceries,230,Food,False\n")
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data_input = input_file.read_bytes()

    assert not os.path.samefile(input_file, output_file)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file),
            "--overwrite"
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    assert result.returncode == 0
    assert "Input and output paths refer to the same file" not in result.stderr
    assert binary_data_input == input_file.read_bytes()

def test_display_csv_error(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_bytes(
        b"description,amount,category,reimbursable\n"
        b"Taxi,\xff,Transport,True\n"
    )
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data_output = output_file.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file),
            "--overwrite"
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    assert result.returncode == 1
    assert f"Unable to decode CSV file '{str(input_file)}': invalid text encoding." in result.stderr
    assert "Traceback (most recent call last)" not in result.stderr
    assert result.stdout == ""
    assert binary_data_output == output_file.read_bytes()

def test_reject_existing_output(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    output_file = d / "report.txt"
    input_file.write_text(
        "description,amount,category,reimbursable\n"
        "Spotify,40,Subscription,False\n", encoding="utf-8")
    output_file.write_text("Hello, world!\n", encoding="utf-8")
    binary_data_input = input_file.read_bytes()
    binary_data_output = output_file.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file)
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    assert result.returncode == 1
    assert "already exists" in result.stderr
    assert "--overwrite" in result.stderr
    assert result.stdout == ""
    assert "Traceback (most recent call last)" not in result.stderr
    assert binary_data_input == input_file.read_bytes()
    assert binary_data_output == output_file.read_bytes()

def test_allow_existing_output_overwrite(tmp_path):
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

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(output_file),
            "--overwrite"
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )
    output = output_file.read_text(encoding="utf-8")

    assert result.returncode == 0
    assert result.stderr == ""
    assert binary_data_output != output_file.read_bytes()
    assert "The grand total is 335.00 MAD" in output
    assert "Selected Threshold: 200.00 MAD" in output
    assert binary_data_input == input_file.read_bytes()

def test_overwrite_rejects_identical_input_output(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    input_file = d / "expenses.csv"
    input_file.write_text(
        "description,amount,category,reimbursable\n"
        "Spotify,40,Subscription,False\n"
        "Taxi,65,Transport,True\n"
        "Groceries,230,Food,False\n", encoding="utf-8")
    binary_data_input = input_file.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "expense_data_processor.expense_entry",
            "--input", str(input_file),
            "--output", str(input_file),
            "--overwrite"
        ],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        cwd=tmp_path
    )

    assert result.returncode == 1
    assert "Input and output paths refer to the same file." in result.stderr
    assert "Traceback (most recent call last)" not in result.stderr
    assert result.stdout == ""
    assert binary_data_input == input_file.read_bytes()