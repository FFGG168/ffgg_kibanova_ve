#!/bin/bash

script_dir=$(dirname -- "${BASH_SOURCE[0]}")
students=${1:-$script_dir/students.txt}

echo "Имена:"
awk '{ print $1 }' "$students"
echo "Оценки:"
awk '{ print $2 }' "$students"
echo "Номер строки и имя:"
awk '{ print NR, $1 }' "$students"
