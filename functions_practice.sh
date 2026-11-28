#!/bin/bash

arguments() {
    printf "%s\n" "$#"
    for arg in "$@"; do
        printf "%s\n" "$arg"
    done
}

arguments 
arguments "Alice"
arguments "Alice" "Bob" "Charlie"

car="BMW"
model=2018

update_car() {
    local car="Mercedes"
    car_engine() {
        printf "His %s is diesel\n" "$car"
    }
    ((model++))
    printf "His car is a %s %s model.\n" "$car" "$model"
    car_engine
}

update_car
printf "His car is a %s %s model.\n" "$car" "$model"

regular_file() { [[ -f "$1" ]]; }

regular_file "expenses.csv"
echo $?

regular_file "expense1.csv"
echo $?

regular_file "tests/"
echo $?

check_number() {
    if [[ "$1" -gt 0 ]]; then
        return 0
    else
        #exit 1
        return 1
    fi
}

check_number 10
check_number -4
printf "The check is done\n"

get_abs_path() {
    if [ -z "$1" ] || [ ! -d "$1" ]; then
        return 1
    fi
    (cd -P -- "$1" 2>/dev/null && pwd -P)
}

if target_path=$(get_abs_path "freelance/day20_expense_data_processor"); then
    printf "Resolved path: %s\n" "$target_path"
else
    printf "Failed to access directory.\n" >&2
fi

counter=10

update_counter() {
    ((counter++))
    printf "%s\n" "$counter"
}

printf "%s\n" "$counter"

update_counter

printf "%s\n" "$counter"

result="$(update_counter)"

printf "Captured result: %s\n" "$result"
printf "After command substitution: %s\n" "$counter"