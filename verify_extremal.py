"""Resolve zero records at the larger target when the graph is triangle-free."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from verify_circulant import verify


def verify_independence_at_most(n, steps, upper_bound):
    def edge(u, v):
        difference = abs(v - u)
        return difference != 0 and bool(steps & (1 << (min(difference, n - difference) - 1)))

    for a, b, c in combinations(range(n), 3):
        if edge(a, b) and edge(a, c) and edge(b, c):
            raise ValueError(f"distance mask {steps:#x} has a triangle")
    nonneighbors = [
        sum(1 << v for v in range(n) if u != v and not edge(u, v)) for u in range(n)
    ]
    visited = 0

    def exists(options, need):
        nonlocal visited
        visited += 1
        if need == 0:
            return True
        while options.bit_count() >= need:
            bit = options & -options
            options ^= bit
            if exists(options & nonneighbors[bit.bit_length() - 1], need - 1):
                return True
        return False

    # A cyclic translation takes one vertex of any nonempty independent set to zero.
    if exists(nonneighbors[0], upper_bound):
        raise ValueError(f"distance mask {steps:#x} has an independent set larger than {upper_bound}")
    return visited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", type=int)
    parser.add_argument("lower", type=Path)
    parser.add_argument("upper", type=Path)
    parser.add_argument("--lower-target", type=int, choices=(10, 11), default=10)
    args = parser.parse_args()
    n = args.order
    target = args.lower_target
    try:
        lower = verify(n, target, args.lower.read_bytes())
        upper = verify(n, target + 1, args.upper.read_bytes())
        if lower["unresolved_masks"]:
            raise ValueError(f"the size-{target} census must be complete")
        result = []
        for mask in upper["unresolved_masks"]:
            visited = verify_independence_at_most(n, mask, target)
            distances = [i for i in range(1, n // 2 + 1) if mask >> (i - 1) & 1]
            result.append({"distance_mask": mask, "distances": distances,
                           "beta": target, "independent_set_search_nodes": visited})
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({
        "order": n,
        "normalization": ("all nonempty distance sets" if n == 40 else
                          "nonempty distance sets containing 1; representatives can repeat"),
        f"size{target}_sha256": lower["certificate_sha256"],
        f"size{target + 1}_sha256": upper["certificate_sha256"],
        "nonempty_distance_sets": lower["nonempty_distance_sets"],
        f"records_size{target + 1}": upper["records"],
        ("exactly_ten_triangle_free_graphs" if target == 10 else
         "exactly_eleven_triangle_free_graphs"): result,
    }, indent=2))


if __name__ == "__main__":
    main()
