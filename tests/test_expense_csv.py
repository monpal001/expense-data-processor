from expense_data_processor.expense_csv import csv_instances, CSVValidationError
from expense_data_processor.expense_model import ExpenseEntry
import pytest, csv

def test_valid_csv_loads_expense_entries(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with p.open(mode='a', encoding="utf-8") as file:
        file.write("Spotify,40,Subscription,False\n")
        file.write("Taxi,65,Transport,True\n")
        file.write("Groceries,230,Food,False")

    instances = csv_instances(p)

    assert len(instances) == 3
    for instance in instances:
        assert isinstance(instance, ExpenseEntry)
    assert instances[0].description == "Spotify"
    assert instances[1].description == "Taxi"
    assert instances[2].description == "Groceries"
    assert instances[0].amount == 40
    assert instances[1].amount == 65
    assert instances[2].amount == 230
    assert instances[0].category == "Subscription"
    assert instances[1].category == "Transport"
    assert instances[2].category == "Food"
    assert instances[0].reimbursable is False
    assert instances[1].reimbursable is True
    assert instances[2].reimbursable is False

def test_empty_csv_raises_validation_error(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.touch()

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert not str(exc_info.value) == f"{p} is empty or missing its header row. Please add the required column headers and try again."

def test_csv_without_records_raises_validation_error(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == "The CSV file contains no expense records. Please add at least one valid expense and try again."

@pytest.mark.parametrize(
        "csv_header,missing_column", 
        [
            (
                "amount,category,reimbursable\n",
                "description"
            ),
            (
                "description,category,reimbursable\n",
                "amount"
            ),
            (
                "description,amount,reimbursable\n",
                "category"
            ),
            (
                "description,amount,category\n",
                "reimbursable"
            )
        ],
        ids=[
            "description",
            "amount",
            "category",
            "reimbursable"
        ]
    )

def test_missing_required_headers(tmp_path, csv_header, missing_column):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text(csv_header, encoding="utf-8")

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == f"Missing required column '{missing_column}' in {p}. Please add the column to the CSV header and try again."

def test_duplicate_csv_headers(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    header = "description,amount,category,reimbursable,amount"
    p.write_text(f"{header}\n", encoding="utf-8")

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == f"Duplicate column 'amount' found in {p}. Each column header must be unique. Please correct the CSV header and try again."

@pytest.mark.parametrize(
        "invalid_value_raw,column_affected", 
        [
            (
                ",40,Subscription,False\n",
                "description"
            ),
            (
                "Spotify,,Subscription,False\n",
                "amount"
            ),
            (
                "Spotify,40, ,False\n",
                "category"
            ),
            (
                "Spotify,40,Subscription\n",
                "reimbursable"
            )
        ],
        ids=[
            "description",
            "amount",
            "category",
            "reimbursable"
        ]
    )

def test_missing_record_values(tmp_path, invalid_value_raw, column_affected):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with p.open(mode='a', encoding="utf-8") as input_file:
        input_file.write(invalid_value_raw)

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == f"Missing or empty {column_affected} in CSV row 2. Please provide a valid {column_affected} and try again."

@pytest.mark.parametrize(
            "scenario,invalid_amount_value,expected_behavior", 
            [
                (
                    "Invalid amount",
                    "abc",
                    "Please correct the CSV file and try again."
                ),
                (
                    "Negative amount",
                    -50,
                    "Please enter a non-negative amount and try again."
                ),
                (
                    "Non-finite amount",
                    "NaN",
                    "Please provide a finite numeric amount and try again."
                ),
                (
                    "Non-finite amount",
                    "Infinity",
                    "Please provide a finite numeric amount and try again."
                )
            ],
            ids=[
                "invalid_amount",
                "negative_amount",
                "non-finite_amount",
                "non-finite_amount",
            ]
        )

def test_invalid_expense_amounts(tmp_path, scenario, invalid_amount_value, expected_behavior):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with p.open(mode='a', encoding="utf-8") as input_file:
        input_file.write(f"Spotify,{invalid_amount_value},Subscription,False\n")

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == f"{scenario} '{invalid_amount_value}' for expense 'Spotify' in CSV row 2. {expected_behavior}"

@pytest.mark.parametrize(
            "invalid_input", 
            [
                ("Yes"),
                ("No"),
                ("1"),
                ("maybe")
            ]
        )

def test_invalid_reimbursable_values(tmp_path, invalid_input):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with p.open(mode="a", encoding="utf-8") as input_file:
        input_file.write(f"Spotify,40,Subscription,{invalid_input}\n")

    with pytest.raises(CSVValidationError) as exc_info:
        csv_instances(p)

    assert str(exc_info.value) == f"Invalid reimbursable value '{invalid_input}' in CSV row 2. Expected 'True' or 'False' (case-insensitive). Please correct the CSV file and try again."

def test_missing_csv_file(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"

    with pytest.raises(FileNotFoundError):
        csv_instances(p)

def test_csv_with_surplus_fields(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "expenses.csv"
    p.write_text("description,amount,category,reimbursable\n", encoding="utf-8")
    with p.open(mode="a", encoding="utf-8") as input_file:
        input_file.write("Taxi,10,Transport,True,False\n")

    with pytest.raises(CSVValidationError):
        csv_instances(p)

def test_invalid_utf_8_encoding(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "invalid.csv"
    p.write_bytes(
        b"description,amount,category,reimbursable\n"
        b"Taxi,\xff,Transport,True\n"
    )

    with pytest.raises(CSVValidationError) as excinfo:
        csv_instances(p)

    assert str(excinfo.value) == f"Unable to decode CSV file '{str(p)}': invalid text encoding."
    assert isinstance(excinfo.value.__cause__, UnicodeDecodeError)

def test_csv_parser_failure(tmp_path):
    d = tmp_path / "sub"
    d.mkdir()
    p = d / "invalid.csv"
    p.write_text(
        "description,amount,category,reimbursable\n"
        "Taxiiiiiiiiiiiiiiiiii,100,Transport,True\n",
        encoding="utf-8"
    )

    original_limit = csv.field_size_limit()

    try:
        csv.field_size_limit(20)

        with pytest.raises(CSVValidationError) as excinfo:
            csv_instances(p)

    finally:
        csv.field_size_limit(original_limit)

    assert str(excinfo.value) == f"Unable to parse CSV file '{p}': field larger than field limit (20)"
    assert isinstance(excinfo.value.__cause__, csv.Error)