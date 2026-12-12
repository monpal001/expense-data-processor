#!/bin/bash

total_test_counter=0
failure_counter=0
failed_test=()

error_message() {
    printf "%s\n" "$1" >&2
    exit 1
}

aggregate_result() {
    ((total_test_counter++))
    if [ "$1" -ne 0 ]; then
        ((failure_counter++))
        failed_test+=("$2")
    fi
}

# Called indirectly through EXIT traps.
# shellcheck disable=SC2329
cleanup() {
    if [ -n "$1" ] && [ -e "$1" ]; then
        if ! rm -rf "$1"; then
            error_message "Cleanup error: Failed to remove temporary test directory."
        fi
    fi
}

prepare_execution_environment() {
    local PROJECT_DIR
    if ! PROJECT_DIR="$(pwd -P)"; then
        error_message "Setup error: Failed to resolve the current working directory."
    fi

    if ! cp "run_expense_report.sh" "$1/run_expense_report.sh"; then
        error_message "Setup error: Failed to copy run_expense_report.sh into the temporary test directory."
    fi

    cd "$1" || error_message "Setup error: Unable to enter temporary test directory."

    if ! ln -s "$PROJECT_DIR/.venv" "$1/.venv"; then
        error_message "Setup error: Failed to create symbolic link to the project's virtual environment."
    elif [ ! -x "$1/.venv/bin/python" ]; then
        error_message "Setup error: Virtual environment Python interpreter is missing or not executable."
    fi
}

create_csv_fixture() {
    printf "%s\n" \
        "description,amount,category,reimbursable" \
        "Spotify,40,Subscription,False" \
        "Taxi,65,Transport,True" \
        "Groceries,230,Food,False" \
        > "$1/expenses.csv" || error_message "Setup error: Failed to create expense CSV test fixture."

    if ! cp "$1/expenses.csv" "$1/expenses.csv.bak"; then
        error_message "Setup error: Failed to create backup of expense CSV test fixture."
    fi
}

verify_cleanup() {
    if [ -d "$1" ] || [ -e "$1" ] || [ -L "$1" ]; then
        printf "Cleanup error: Temporary test directory still exists after cleanup.\n" >&2
        return 1
    else
        return 0
    fi
}

search_threshold_section() {
    awk -v w="$1" '
        /3\. EXPENSES ABOVE THRESHOLD/,/4\. REIMBURSABLE EXPENSES SUMMARY/ { 
            if (index($0, w)) { found=1; exit } 
        } 
        END { exit !found }
    ' "$2"
}

create_output_fixture() {
    printf "Hello world!" > "$1/output_file.txt" || error_message "Setup error: Failed to create output report test fixture."

    if ! cp "$1/output_file.txt" "$1/output_file.txt.bak"; then
        error_message "Setup error: Failed to create backup of output report test fixture."
    fi
}

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Successful report generation test"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi
    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Successful report generation test"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Missing input CSV file"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" nonexistent.csv output_file.txt >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the missing input CSV file."
        elif [ -e nonexistent.csv ] || [ -L nonexistent.csv ]; then 
            error_message "Assertion error: Input CSV file was unexpectedly created during execution."
        elif ! grep -q "Input CSV file 'nonexistent\.csv' does not exist\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected missing-input CSV diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        else
            exit 0
        fi
    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Missing input CSV file"
fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Missing input argument"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt" stderr.log; then
            error_message "Assertion error: Expected missing input argument diagnostic not found in stderr."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected missing input argument diagnostic not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the missing input arguments."
        else
            exit 0
        fi
    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Missing input argument"
fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Missing output argument"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt" stderr.log; then
            error_message "Assertion error: Expected missing output argument diagnostic not found in stderr."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected missing output argument diagnostic not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the missing output arguments."
        else
            exit 0
        fi
    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Missing output argument"
fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Explicit valid threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 50 >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 50.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 50 MAD not found in the threshold section."
        elif ! awk '/3\. EXPENSES ABOVE THRESHOLD/,/4\. REIMBURSABLE EXPENSES SUMMARY/ { if (/Taxi/) w1=1; if (/Groceries/) w2=1 } END { exit !(w1 && w2) }' output_file.txt; then
            error_message "Assertion error: Expected both Taxi and Groceries expenses in the threshold section, but one or both are missing."
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the specified threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Explicit valid threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Default threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 200.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 200 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Taxi expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Default threshold"

fi


if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Threshold equality boundary"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 65 >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 65.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 65 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the specified threshold."
        elif search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Taxi expense was unexpectedly included in the threshold section despite being equal to the specified threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Threshold equality boundary"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Negative Threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt -50 >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: Invalid threshold\. Please enter a non-negative amount (0 or greater)\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected negative threshold validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the negative threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Negative Threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Non-numeric Threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt abc >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: argument --threshold: invalid float value: 'abc'" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected non-numeric threshold validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the non-numeric threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Non-numeric Threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Zero threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 0 >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 0.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 0 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif ! search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Expected Spotify expense in the threshold section, but it's missing."
        elif ! search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Expected Taxi expense in the threshold section, but it's missing." 
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Zero threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "NaN threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt NaN >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: Invalid threshold: must be a finite, non-negative number\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected NaN threshold validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the non-finite threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "NaN threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Positive infinity threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt inf >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: Invalid threshold: must be a finite, non-negative number\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected positive infinity threshold validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the positive infinity threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Positive infinity threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Negative infinity threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt -inf >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: argument --threshold: expected one argument" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected missing threshold argument diagnostic for negative infinity (-inf) not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created despite the negative infinity threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Negative infinity threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Decimal threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 64.99 >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 64.99 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 64.99 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif ! search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Expected Taxi expense in the threshold section, but it's missing." 
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the specified threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Decimal threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Existing output report without --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Output report 'output_file\.txt' already exists\. Use --overwrite to replace it\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected existing output report validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report file was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Existing output report without --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Existing output report with --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was deleted."
        elif cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Existing output report was not replaced despite explicit overwrite authorization."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 200.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 200 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Taxi expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Existing output report with --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Existing output report with --overwrite and an explicit threshold"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 50 --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e output_file.txt ]; then
            error_message "Assertion error: Expected output report was deleted."
        elif cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Existing output report was not replaced despite explicit overwrite authorization."
        elif ! grep -q "The grand total is 335\.00 MAD" output_file.txt; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 50.00 MAD" output_file.txt; then
            error_message "Assertion error: Expected threshold of 50 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" output_file.txt; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif ! search_threshold_section "Taxi" output_file.txt; then
            error_message "Assertion error: Expected Taxi expense in the threshold section, but it's missing." 
        elif search_threshold_section "Spotify" output_file.txt; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the specified threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Existing output report with --overwrite and an explicit threshold"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Invalid threshold with --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt -50 --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 2 ]; then
            error_message "Assertion error: Expected exit status 2, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 2" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 2 not found in stderr."
        elif ! grep -q "expense_entry\.py: error: Invalid threshold\. Please enter a non-negative amount (0 or greater)\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected negative threshold validation diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 2" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 2 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Existing output report was replaced despite the invalid threshold."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Invalid threshold with --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Missing input CSV file with --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" nonexistent.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Input CSV file 'nonexistent\.csv' does not exist\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected missing-input CSV diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif [ -e nonexistent.csv ] || [ -L nonexistent.csv ]; then 
            error_message "Assertion error: Input CSV file was unexpectedly created during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Existing output report was replaced despite the missing input csv."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Missing input CSV file with --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Identical input and output paths with --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv expenses.csv --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Input and output paths refer to the same file\. Refusing to overwrite the source CSV\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected identical input and output paths diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Identical input and output paths with --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Input and output referring to the same file through a hard link"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        if ! ln "$TEST_DIR/expenses.csv" "$TEST_DIR/output_file.txt"; then
            error_message "Setup error: Failed to create hard link to the input CSV test fixture."
        fi

        if ! cp "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Setup error: Failed to create backup of output hard link."
        fi

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Input and output paths refer to the same file\. Refusing to overwrite the source CSV\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected input and output paths referring to the same file diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output hardlink was modified during execution."
        elif [ -L "$TEST_DIR/output_file.txt" ] || ! [ "$TEST_DIR/expenses.csv" -ef "$TEST_DIR/output_file.txt" ]; then
            error_message "Assertion error: output_file.txt became a symlink or no longer shares an inode with expenses.csv."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Input and output referring to the same file through a hard link"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Input and output referring to the same file through a symbolic link"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        if ! ln -s "$TEST_DIR/expenses.csv" "$TEST_DIR/output_file.txt"; then
            error_message "Setup error: Failed to create symbolic link to the input CSV test fixture."
        fi

        if ! cp "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Setup error: Failed to create backup of output symbolic link."
        fi

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Input and output paths refer to the same file\. Refusing to overwrite the source CSV\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected input and output paths referring to the same file diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output symbolic link was modified during execution."
        elif ! { [ -L "$TEST_DIR/output_file.txt" ] && [ "$TEST_DIR/expenses.csv" -ef "$TEST_DIR/output_file.txt" ] &&  [ "$(readlink "$TEST_DIR/output_file.txt")" = "$TEST_DIR/expenses.csv" ]; }; then
            error_message "Assertion error: Output symbolic link type, target pathname, or filesystem identity was not preserved during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Input and output referring to the same file through a symbolic link"

fi


if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Invalid CSV content with --overwrite"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        printf "%s\n" \
        "description,amount,category,reimbursable" \
        "Spotify,,Subscription,False" \
        "Taxi,65,Transport,True" \
        "Groceries,230,Food,False" \
        > "$TEST_DIR/expenses.csv" || error_message "Setup error: Failed to create expense CSV test fixture."

        if ! cp "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Setup error: Failed to create backup of expense CSV test fixture."
        fi

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Failure, exit code: 1" stderr.log; then
            error_message "Assertion error: Expected failure notification with exit code 1 not found in stderr."
        elif ! grep -q "Error: Missing or empty amount in CSV row 2\. Please provide a valid amount and try again\." "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected invalid csv content diagnostic not found in the operational log."
        elif ! grep -q ":Failure, exit code: 1" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected failure record with exit code 1 not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report file was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Invalid CSV content with --overwrite"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Unrecognized optional flag"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --unknown >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt --overwrite" stderr.log; then
            error_message "Assertion error: Expected unrecognized flag diagnostic not found in stderr."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt --overwrite" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected unrecognized flag diagnostic not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Unrecognized optional flag"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Unrecognized fourth argument"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 50 --unknown >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt --overwrite" stderr.log; then
            error_message "Assertion error: Expected usage diagnostic for the unrecognized fourth argument not found in stderr."
        elif ! grep -q ":usage: run_expense_report\.sh input_file\.csv output_file\.txt --overwrite" "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected usage diagnostic for the unrecognized fourth argument not found in the operational log."
        elif [ -e output_file.txt ] || [ -L output_file.txt ]; then
            error_message "Assertion error: Output report was unexpectedly created."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Unrecognized fourth argument"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Excess positional arguments"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt 50 --overwrite extra >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q ":Error: expected at most 4 arguments, got 5\." stderr.log; then
            error_message "Assertion error: Expected Error diagnostic for the excess positional arguments not found in stderr."
        elif ! grep -q ":Error: expected at most 4 arguments, got 5\." "$TEST_DIR/expense_errors.log"; then
            error_message "Assertion error: Expected Error diagnostic for the excess positional arguments not found in the operational log."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report file was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Excess positional arguments"

fi
        
if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Input and output paths containing spaces"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        prepare_execution_environment "$TEST_DIR"

        printf "%s\n" \
        "description,amount,category,reimbursable" \
        "Spotify,40,Subscription,False" \
        "Taxi,65,Transport,True" \
        "Groceries,230,Food,False" \
        > "$TEST_DIR/business expenses.csv" || error_message "Setup error: Failed to create expense CSV test fixture."

        if ! cp "$TEST_DIR/business expenses.csv" "$TEST_DIR/business expenses.csv.bak"; then
            error_message "Setup error: Failed to create backup of expense CSV test fixture."
        fi

        "$TEST_DIR/run_expense_report.sh" "business expenses.csv" "expense report.txt" >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 0 ]; then
            error_message "Assertion error: Expected exit status 0, got $cmd_status."
        elif ! grep -q ": Success" stdout.log; then
            error_message "Assertion error: Expected success message not found in stdout."
        elif [ -s stderr.log ]; then
            error_message "Assertion error: Expected empty stderr, but error output was detected."
        elif [ ! -e "expense report.txt" ]; then
            error_message "Assertion error: Expected output report was not created."
        elif ! grep -q "The grand total is 335\.00 MAD" "expense report.txt"; then 
            error_message "Assertion error: Expected grand total of 335.00 MAD not found in report."
        elif ! search_threshold_section "Selected Threshold: 200.00 MAD" "expense report.txt"; then
            error_message "Assertion error: Expected threshold of 200 MAD not found in the threshold section."
        elif ! search_threshold_section "Groceries" "expense report.txt"; then
            error_message "Assertion error: Expected Groceries expense in the threshold section, but it's missing."
        elif search_threshold_section "Spotify" "expense report.txt"; then
            error_message "Assertion error: Spotify expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif search_threshold_section "Taxi" "expense report.txt"; then
            error_message "Assertion error: Taxi expense was unexpectedly included in the threshold section despite being below the default threshold."
        elif ! cmp -s "$TEST_DIR/business expenses.csv" "$TEST_DIR/business expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! grep -q ": Success" "$TEST_DIR/expense_errors.log"; then 
            error_message "Assertion error: Expected success record not found in operational log."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Input and output paths containing spaces"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Missing Python interpreter"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        if ! cp "run_expense_report.sh" "$TEST_DIR/run_expense_report.sh"; then
            error_message "Setup error: Failed to copy run_expense_report.sh into the temporary test directory."
        fi

        cd "$TEST_DIR" || error_message "Setup error: Unable to enter temporary test directory."

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?
        
        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q "Error: The project's Python interpreter does not exist\. Ensure the virtual environment is correctly configured\." stderr.log; then
            error_message "Assertion error: Expected Missing Python interpreter diagnostic not found in stderr."
        elif [ -e "$TEST_DIR/expense_errors.log" ] || [ -L "$TEST_DIR/expense_errors.log" ]; then
            error_message "Assertion error: Operational log was unexpectedly created."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Missing Python interpreter"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Python interpreter path is not a regular file"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        if ! cp "run_expense_report.sh" "$TEST_DIR/run_expense_report.sh"; then
            error_message "Setup error: Failed to copy run_expense_report.sh into the temporary test directory."
        fi

        cd "$TEST_DIR" || error_message "Setup error: Unable to enter temporary test directory."

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        mkdir -p .venv/bin/python || error_message "Setup error: Failed to create directory at the configured Python interpreter path." 

        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q "Error: The configured Python interpreter path does not refer to a regular file\. Aborting execution\." stderr.log; then
            error_message "Assertion error: Expected invalid Python interpreter file type diagnostic not found in stderr."
        elif [ -e "$TEST_DIR/expense_errors.log" ] || [ -L "$TEST_DIR/expense_errors.log" ]; then
            error_message "Assertion error: Operational log was unexpectedly created."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Python interpreter path is not a regular file"

fi

if ! TEST_DIR="$(mktemp -d)"; then
    printf "Setup error: Failed to create temporary test directory.\n" >&2
    aggregate_result 1 "Non-executable Python interpreter"
else
    (
        trap 'cleanup "$TEST_DIR"' EXIT

        if ! cp "run_expense_report.sh" "$TEST_DIR/run_expense_report.sh"; then
            error_message "Setup error: Failed to copy run_expense_report.sh into the temporary test directory."
        fi

        cd "$TEST_DIR" || error_message "Setup error: Unable to enter temporary test directory."

        create_csv_fixture "$TEST_DIR"

        create_output_fixture "$TEST_DIR"

        mkdir -p .venv/bin || error_message "Setup error: Failed to create the virtual environment bin directory."

        touch .venv/bin/python || error_message "Setup error: Failed to create non-executable Python interpreter test fixture."
        
        "$TEST_DIR/run_expense_report.sh" expenses.csv output_file.txt --overwrite >stdout.log 2>stderr.log
        cmd_status=$?

        if [ "$cmd_status" -ne 1 ]; then
            error_message "Assertion error: Expected exit status 1, got $cmd_status."
        elif [ -s stdout.log ]; then
            error_message "Assertion error: Expected empty stdout, but unexpected output was detected."
        elif ! grep -q "Error: The project's Python interpreter is not executable\. Check its file permissions\." stderr.log; then
            error_message "Assertion error: Expected non-executable Python interpreter diagnostic not found in stderr." 
        elif [ -e "$TEST_DIR/expense_errors.log" ] || [ -L "$TEST_DIR/expense_errors.log" ]; then
            error_message "Assertion error: Operational log was unexpectedly created."
        elif ! cmp -s "$TEST_DIR/expenses.csv" "$TEST_DIR/expenses.csv.bak"; then
            error_message "Assertion error: Input CSV was modified during execution."
        elif ! cmp -s "$TEST_DIR/output_file.txt" "$TEST_DIR/output_file.txt.bak"; then
            error_message "Assertion error: Output report was modified during execution."
        else
            exit 0        
        fi

    )
    status=$?
    if ! verify_cleanup "$TEST_DIR"; then
        status=1
    fi
    
    aggregate_result "$status" "Non-executable Python interpreter"

fi

passed_test=$((total_test_counter - failure_counter))

printf "========== Regression Test Summary ==========\n"

printf "Total tests: %s\n" "$total_test_counter"

printf "Passed: %s\n" "$passed_test"

printf "Failed: %s\n\n" "$failure_counter"

if [ "$failure_counter" -eq 0 ]; then
    printf "All regression tests passed.\n"
    exit 0
else
    printf "Failed tests:\n"
    for i in "${!failed_test[@]}"; do 
        printf "%s. %s\n" "$((i + 1))" "${failed_test[$i]}"
    done
    printf "\n"
    printf "Regression test suite failed.\n"
    exit 1
fi

        
        
        






        


        
        








        
        







