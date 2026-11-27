"""Replay positive witnesses for a circulant census independently of C."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from math import isqrt
from pathlib import Path
from struct import iter_unpack


def verify(n, target, data):
    if not 3 <= n <= 47 or (n != 40 and any(n % d == 0 for d in range(2, isqrt(n) + 1))):
        raise ValueError("n must be 40 or an odd prime at most 47")
    if not 1 <= target <= n:
        raise ValueError("target must be between 1 and n")
    count = (1 << (n // 2)) - 1 if n == 40 else 1 << (n // 2 - 1)
    if len(data) != 8 * count:
        raise ValueError(f"expected exactly {count} records, found {len(data)} bytes")

    # Lookup derived from the distance definition, with no use of the C search.
    distance = [0] + [1 << (min(i, n - i) - 1) for i in range(1, n)]
    by_degree = {}
    unresolved = []
    for index, (word,) in enumerate(iter_unpack("<Q", data)):
        steps = index + 1 if n == 40 else 2 * index + 1
        antipodal = n == 40 and bool(steps & (1 << (n // 2 - 1)))
        bucket = by_degree.setdefault(2 * steps.bit_count() - int(antipodal), Counter())
        if word == 0:
            unresolved.append(steps)
            bucket["unresolved"] += 1
            continue
        is_k4 = bool(word >> 63)
        mask = word & ((1 << 63) - 1)
        if mask >> n or mask.bit_count() != (4 if is_k4 else target):
            raise ValueError(f"wrong witness size or vertex for distance mask {steps:#x}")
        vertices = [v for v in range(n) if mask >> v & 1]
        if is_k4:
            if not all(steps & distance[v - u] for u, v in combinations(vertices, 2)):
                raise ValueError(f"false K4 for distance mask {steps:#x}")
            bucket["k4"] += 1
            continue

        # In a K4-free graph these are exactly its maximal cliques of size >=2.
        # The check also works for arbitrary graphs: no triangle and no lone edge
        # is a sufficient condition for containing no maximal clique of size >=2.
        adjacent = [set() for _ in range(n)]
        for u, v in combinations(vertices, 2):
            if steps & distance[v - u]:
                if adjacent[u] & adjacent[v]:
                    raise ValueError(f"triangle in free set for distance mask {steps:#x}")
                adjacent[u].add(v)
                adjacent[v].add(u)
                if not any(steps & distance[w - u] and steps & distance[w - v] for w in range(n)):
                    raise ValueError(f"lone edge in free set for distance mask {steps:#x}")
        bucket["free_set"] += 1

    totals = sum(by_degree.values(), Counter())
    return {
        "order": n,
        "target": target,
        "nonempty_distance_sets": count,
        "empty_graph_has_free_set": True,
        "records": dict(totals),
        "by_degree": by_degree,
        "unresolved_masks": unresolved,
        "certificate_sha256": hashlib.sha256(data).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", type=int)
    parser.add_argument("target", type=int)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        summary = verify(args.order, args.target, args.certificate.read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["unresolved_masks"]:
        parser.exit(3, "Census incomplete: some graphs lack a positive witness.\n")


if __name__ == "__main__":
    main()
