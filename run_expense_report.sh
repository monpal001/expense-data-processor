#!/bin/bash

resolve_script_directory() {
    if ! SCRIPT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P); then
        printf "Error: Failed to determine the script directory. Aborting execution.\n" >&2
        exit 1
    fi
}

validate_interpreter() {
    PYTHON_INTERPRETER="$SCRIPT_DIR/.venv/bin/python"
    if [[ ! -e "$PYTHON_INTERPRETER" && ! -L "$PYTHON_INTERPRETER" ]]; then
        printf "Error: The project's Python interpreter does not exist. Ensure the virtual environment is correctly configured.\n" >&2
        exit 1
    elif [[ ! -f "$PYTHON_INTERPRETER" ]]; then
        printf "Error: The configured Python interpreter path does not refer to a regular file. Aborting execution.\n" >&2
        exit 1
    elif [[ ! -x "$PYTHON_INTERPRETER" ]]; then
        printf "Error: The project's Python interpreter is not executable. Check its file permissions.\n" >&2
        exit 1
    fi
}

get_absolute_path() {
    "$PYTHON_INTERPRETER" -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$1"
}

validate_path_canonicalization() {
    LOG_FILE="$SCRIPT_DIR/expense_errors.log"

    if ! logging_file_path=$(get_absolute_path "$LOG_FILE"); then
        printf "Error: Failed to resolve the operational log path. Aborting execution.\n" >&2
        exit 1
    fi
    if ! input_csv_path=$(get_absolute_path "$1"); then
        printf "Error: Failed to resolve the input CSV path. Aborting execution.\n" >&2
        exit 1
    fi
    if ! output_report_path=$(get_absolute_path "$2"); then
        printf "Error: Failed to resolve the output report path. Aborting execution.\n" >&2
        exit 1
    fi
}

prevent_filesystem_collision() {
    shopt -s nocasematch

    if [[ "$input_csv_path" -ef "$logging_file_path" || "$input_csv_path" == "$logging_file_path" ]]; then
        printf "Error: Input CSV and log paths refer to the same file. Refusing to modify the source data.\n" >&2
        exit 1
    elif [[ "$output_report_path" -ef "$logging_file_path" || "$output_report_path" == "$logging_file_path" ]]; then
        printf "Error: Output report and log paths refer to the same file. Refusing to overwrite the operational log.\n" >&2
        exit 1
    fi

    shopt -u nocasematch
}

error_message() {
    printf "%s:%s\n" "$RIGHT_NOW" "$1" | tee -a "$LOG_FILE" >&2
    exit 1
}  

validate_arguments() {
    local message_input_output="usage: run_expense_report.sh input_file.csv output_file.txt"
    local message_third_fourth_arg="usage: run_expense_report.sh input_file.csv output_file.txt --overwrite"
    if [[ $# -gt 4 ]]; then
        error_message "Error: expected at most 4 arguments, got $#."
    fi
    if [ "$1" = "" ]; then
        error_message "$message_input_output"
    fi
    input_csv="$1"
    if [ "$2" = "" ]; then
        error_message "$message_input_output"
    fi    
    output_report="$2"          
    if [[ $# -gt 2 ]]; then
        if [ "$3" != "" ] && [ "$3" != "--overwrite" ] && [[ "$3" != --* ]]; then
            threshold=("--threshold" "$3")
        elif [ "$3" = "--overwrite" ]; then
            overwrite+=("--overwrite")
            if [[ $# -gt 3 ]]; then
                error_message "$message_third_fourth_arg"
            fi
        else
            error_message "$message_third_fourth_arg"
        fi
    fi
    if [[ $# -gt 3 ]]; then
        if [ "$4" = "--overwrite" ]; then
            overwrite+=("--overwrite")
        else
            error_message "$message_third_fourth_arg"
        fi
    fi
}

open_operational_log() {
    if ! command exec 3>> "$LOG_FILE"; then
        printf "Error: Unable to open the operational log for appending. Application execution aborted.\n" >&2
        exit 1
    fi
}

execute_python_app() {
    "$PYTHON_INTERPRETER" -m expense_data_processor.expense_entry \
        --input "$input_csv" \
        --output "$output_report" \
        "${threshold[@]}" \
        "${overwrite[@]}" >&3 2>&1
}

outcome_resource() {
    printf "%s\n" "$1" >&3 #1 msg
    log_exit_code=$?
    exec 3>&-
}

report_outcome_cleanup_resource() {
    if [ "$1" -eq 0 ]; then
        local msg
        msg=$(printf "%s: Success" "$RIGHT_NOW")
        local error_msg
        error_msg=$(printf "Error: Report generated successfully, but outcome logging failed.\n")
        outcome_resource "$msg" 
        if [ "$log_exit_code" -ne 0 ]; then
            printf "%s\n" "$error_msg" >&2 
            exit 1
        else
            printf "%s\n" "$msg"
        fi
        exit $log_exit_code
    else
        local msg
        msg=$(printf "%s:Failure, exit code: %s" "$RIGHT_NOW" "$1")
        local error_msg
        error_msg=$(printf "Error: Application failed with exit code %s, and outcome logging failed.\n" "$1")
        outcome_resource "$msg" 
        if [ "$log_exit_code" -ne 0 ]; then
            printf "%s\n" "$error_msg" >&2 
        else
            printf "%s\n" "$msg" >&2
        fi
        exit "$1"
    fi
}

resolve_script_directory
validate_interpreter
validate_path_canonicalization "$@"
prevent_filesystem_collision

RIGHT_NOW="$(date +"%Y-%m-%d %H:%M:%S %z")"    
input_csv=
output_report=
threshold=()
overwrite=()

validate_arguments "$@"
open_operational_log
execute_python_app
exit_code=$?
report_outcome_cleanup_resource "$exit_code"