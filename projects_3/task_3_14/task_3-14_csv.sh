#!/bin/bash

script_dir=$(dirname -- "${BASH_SOURCE[0]}")
data=${1:-$script_dir/data.csv}

echo "Названия товаров:"
awk -F, '{ print $2 }' "$data"
echo "Товары дороже 20:"
awk -F, '$3 > 20 { print $2, $3 }' "$data"
awk -F, '{ sum += $3 } END { print "Общая стоимость:", sum + 0 }' "$data"
