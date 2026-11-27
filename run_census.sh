#!/bin/sh
set -eu

cd "$(dirname "$0")"
output=${1:-runs}
mkdir -p "$output"
scratch=$(mktemp -d)
trap 'rm -f "$scratch/search"; rmdir "$scratch"' EXIT
${CC:-cc} -O3 -std=c11 -Wall -Wextra -Werror search_circulant.c -o "$scratch/search"

for order in 40 41 43; do
    for target in 10 11; do
        "$scratch/search" "$order" "$target" 50000 "$output/circulant-$order-$target.words"
    done
    python3 -B verify_extremal.py "$order" \
        "$output/circulant-$order-10.words" "$output/circulant-$order-11.words" \
        > "$output/circulant-$order-audit.json"
    printf 'Verified census of order %s\n' "$order"
done
