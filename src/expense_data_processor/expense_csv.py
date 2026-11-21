import csv, math
from pathlib import Path
from .expense_model import ExpenseEntry

class CSVValidationError(Exception):
        pass

def csv_instances(file: str | Path) -> list[ExpenseEntry]:

    try:
        with open(file, 'r', encoding='UTF-8') as input_file:
            file_dict_reader = csv.DictReader(input_file)
            headers = file_dict_reader.fieldnames

            if headers is None:
                raise CSVValidationError(f"{file} is empty or missing its header row. Please add the required column headers and try again.")
            
            if 'description' not in headers:
                raise CSVValidationError(f"Missing required column 'description' in {file}. Please add the column to the CSV header and try again.")  
            if 'amount' not in headers:
                raise CSVValidationError(f"Missing required column 'amount' in {file}. Please add the column to the CSV header and try again.")
            if 'category' not in headers:
                raise CSVValidationError(f"Missing required column 'category' in {file}. Please add the column to the CSV header and try again.")
            if 'reimbursable' not in headers:
                raise CSVValidationError(f"Missing required column 'reimbursable' in {file}. Please add the column to the CSV header and try again.")

            seen_headers: set[str] = set()
            for i in range(len(headers)):
                if headers[i] in seen_headers:
                    raise CSVValidationError(f"Duplicate column '{headers[i]}' found in {file}. Each column header must be unique. Please correct the CSV header and try again.")
                seen_headers.add(headers[i])
            expenses = list(file_dict_reader)
    except UnicodeDecodeError as exc:
        raise CSVValidationError(f"Unable to decode CSV file '{file}': invalid text encoding.") from exc
    except csv.Error as err:
        raise CSVValidationError(f"Unable to parse CSV file '{file}': {err}") from err
  

    if expenses == []:
        raise CSVValidationError("The CSV file contains no expense records. Please add at least one valid expense and try again.")

    entries: list[ExpenseEntry] = []

    for i in range(len(expenses)):
        if None in expenses[i]:
            raise CSVValidationError(f"Extra fields detected in CSV row {i + 2}. The number of values exceeds the number of column headers. Please correct the CSV file and try again.")

        if expenses[i]['description'] is None or expenses[i]['description'].strip() == "":
            raise CSVValidationError(f"Missing or empty description in CSV row {i + 2}. Please provide a valid description and try again.")

        if expenses[i]['category'] is None or expenses[i]['category'].strip() == "":
            raise CSVValidationError(f"Missing or empty category in CSV row {i + 2}. Please provide a valid category and try again.")

        if expenses[i]['amount'] is None or expenses[i]['amount'].strip() == "":
            raise CSVValidationError(f"Missing or empty amount in CSV row {i + 2}. Please provide a valid amount and try again.")

        if expenses[i]['reimbursable'] is None or expenses[i]['reimbursable'].strip() == "":
            raise CSVValidationError(f"Missing or empty reimbursable in CSV row {i + 2}. Please provide a valid reimbursable and try again.")

        if expenses[i]['reimbursable'].strip().title() == "True":
            reimbursable = True
        elif expenses[i]['reimbursable'].strip().title() == "False":
            reimbursable = False
        else:
            raise CSVValidationError(f"Invalid reimbursable value '{expenses[i]['reimbursable']}' in CSV row {i + 2}. Expected 'True' or 'False' (case-insensitive). Please correct the CSV file and try again.")

        try:
            amount = float(expenses[i]['amount'])
            if amount < 0:
                raise CSVValidationError(f"Negative amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}' in CSV row {i + 2}. Please enter a non-negative amount and try again.")
            elif not math.isfinite(amount):
                raise CSVValidationError(f"Non-finite amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}' in CSV row {i + 2}. Please provide a finite numeric amount and try again.")
        except ValueError as err:
            raise CSVValidationError(f"Invalid amount '{expenses[i]['amount']}' for expense '{expenses[i]['description']}' in CSV row {i + 2}. Please correct the CSV file and try again.") from err

        description = expenses[i]['description'].strip()
        category = expenses[i]['category'].strip()

        entries.append(ExpenseEntry(
            description, 
            amount, 
            category, 
            reimbursable
            ))

    return entries

