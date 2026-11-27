#!/bin/sh
set -eu
cd "$(dirname "$0")"
output=$1
mkdir -p "$output"
scratch=$(mktemp -d)
trap 'rm -f "$scratch/search"; rmdir "$scratch"' EXIT
${CC:-cc} -O3 -std=c11 -Wall -Wextra -Werror search_circulant.c -o "$scratch/search"
for pair in 37:10 47:11; do
    order=${pair%:*}
    lower=${pair#*:}
    upper=$((lower + 1))
    "$scratch/search" "$order" "$lower" 50000 "$output/circulant-$order-$lower.words"
    "$scratch/search" "$order" "$upper" 50000 "$output/circulant-$order-$upper.words"
    python3 -B verify_extremal.py "$order" \
        "$output/circulant-$order-$lower.words" "$output/circulant-$order-$upper.words" \
        --lower-target "$lower" > "$output/circulant-$order-audit.json"
    printf 'Verified census of order %s\n' "$order"
done
