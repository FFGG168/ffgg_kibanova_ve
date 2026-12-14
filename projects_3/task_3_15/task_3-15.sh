#!/bin/bash

# Первый аргумент — имя, остальные — пути для проверки.
name=${1:-Аноним}
echo "Привет, $name!"
[ "$#" -gt 0 ] && shift

if [[ $# -eq 0 ]]; then
    echo "Пути для проверки не переданы."
fi

while [ "$#" -gt 0 ]; do
    path=$1
    if [[ -f "$path" && -r "$path" ]]; then
        printf 'Читаемый файл: %s\n' "$path"
    elif [[ -e "$path" || -L "$path" ]]; then
        printf 'Объект существует: %s\n' "$path"
    else
        printf 'Путь не найден: %s\n' "$path"
    fi
    shift
done
