#!/bin/bash

script_dir=$(dirname -- "${BASH_SOURCE[0]}")
students=${1:-$script_dir/students.txt}

echo "Оценки выше 80:"
awk '$2 > 80 { print $0 }' "$students"
echo "Оценки ниже 70:"
awk '$2 < 70 { print $0 }' "$students"
echo "Первая строка:"
awk 'NR == 1 { print; exit }' "$students"
