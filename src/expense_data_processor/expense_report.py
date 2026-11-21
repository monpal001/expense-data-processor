import tempfile, os
from pathlib import Path
from .expense_model import ExpenseEntry 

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

class ReportWriteError(Exception):
    pass

def report_write(file, generated_at, entries, threshold, overwrite: bool=False):
    target = Path(file)
    tmp_path = None
    operation_failed = False

    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent, 
            mode='w', suffix='.txt', 
            encoding="utf-8", delete=False
        ) as tmp:
            tmp_path = tmp.name

            tmp.write('            BUSINESS EXPENSE REPORT\n')
            tmp.write(f'Generated on: {generated_at.strftime("%Y-%m-%d %H:%M:%S")}\n\n')
            
            tmp.write('1. EXPENSE SUMMARY\n')
            tmp.write(f'The grand total is {total_expenses(entries):.2f} MAD\n\n')
                    
            tmp.write('2. EXPENSES BY CATEGORY\n')
            tmp.write('The category totals:\n')
            for key, value in categories_totals(entries).items():
                tmp.write(f'{key}: {value:.2f} MAD\n')
            tmp.write('\n')
            
            tmp.write('3. EXPENSES ABOVE THRESHOLD\n')
            tmp.write(f'Selected Threshold: {threshold:.2f} MAD\n')
            matches =  threshold_filter(entries, threshold)
            if matches == []:
                tmp.write(f'No expenses found exceeding {threshold:.2f} MAD.\n')
            else:
                tmp.write(f'{"Description":<20} {"Amount (MAD)":>14}  {"Category":<15}\n')
                for i in range(len(matches)):
                    tmp.write(f"{matches[i].description:<20} {matches[i].amount:>14.2f}  {matches[i].category:<15}\n")
            tmp.write('\n')
            
                    
            (reimbursable, non_reimbursable) = reimbursable_total(entries)
            
            tmp.write('4. REIMBURSABLE EXPENSES SUMMARY\n')
            tmp.write(f'The total reimbursable expenses amount to {reimbursable:.2f} MAD.\n\n')
            
            tmp.write('5. NON-REIMBURSABLE EXPENSES SUMMARY\n')
            tmp.write(f'The total non-reimbursable expenses amount to {non_reimbursable:.2f} MAD.')

            tmp.flush()
            os.fsync(tmp.fileno())
        if overwrite:
            os.replace(tmp_path, target)
        else:
            try:
                os.link(tmp_path, target)
            except FileExistsError as exc:
                operation_failed = True
                raise ReportWriteError(f"Output report '{target}' already exists. Use --overwrite to replace it.") from exc
    except OSError as exc:
        operation_failed = True
        raise ReportWriteError(f"Failed to generate or save the expense report to '{target}': {exc}") from exc
    except BaseException:
        operation_failed = True
        raise 
    finally:
        try:
            if tmp_path:
                Path(tmp_path).unlink(missing_ok=True)
        except OSError as err:
            if operation_failed:
                pass
            else:
                raise ReportWriteError(f"Failed to clean up temporary report file '{tmp_path}': {err}") from err