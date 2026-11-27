"""Exact clique-transversal check for a single K4-free graph, using only Python."""

import argparse
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path


def maximal_cliques(n, edges):
    neighbors = [set() for _ in range(n)]
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)

    cliques = set()
    for u, v in edges:
        common = neighbors[u] & neighbors[v]
        if not common:
            cliques.add((1 << u) | (1 << v))
        for w in common:
            if common & neighbors[w]:
                raise ValueError("the input graph contains a K4")
            cliques.add((1 << u) | (1 << v) | (1 << w))
    return tuple(sorted(cliques, key=lambda mask: (mask.bit_count(), mask)))


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


def minimum_transversal(cliques, node_limit):
    visited = 0

    @lru_cache(maxsize=50_000)
    def solve(remaining):
        nonlocal visited
        visited += 1
        if visited > node_limit:
            raise TimeoutError(f"node limit reached ({node_limit:,}); exact result unknown")
        if not remaining:
            return 0

        # Every transversal must choose at least one vertex of this clique.
        best = None
        for vertex in bits(remaining[0]):
            after = tuple(clique for clique in remaining if not clique & vertex)
            candidate = vertex | solve(after)
            if best is None or candidate.bit_count() < best.bit_count():
                best = candidate
        return best

    return solve(cliques), visited


def verify_small_graphs(limit):
    checked = 0
    excluded = 0
    for n in range(limit + 1):
        pairs = tuple(combinations(range(n), 2))
        for edge_bits in range(1 << len(pairs)):
            edges = {pair for j, pair in enumerate(pairs) if edge_bits >> j & 1}
            # Build all cliques from vertex subsets, independently of the fast extractor.
            all_cliques = []
            for size in range(2, n + 1):
                for vertices in combinations(range(n), size):
                    if all(pair in edges for pair in combinations(vertices, 2)):
                        all_cliques.append(frozenset(vertices))
            if any(len(clique) >= 4 for clique in all_cliques):
                try:
                    maximal_cliques(n, edges)
                except ValueError:
                    excluded += 1
                    continue
                raise AssertionError("failed to detect a K4")
            maximal = [c for c in all_cliques if not any(c < d for d in all_cliques)]
            expected = min(
                size for size in range(n + 1)
                if any(all(c.intersection(xs) for c in maximal)
                       for xs in combinations(range(n), size))
            )
            cliques = maximal_cliques(n, edges)
            assert set(cliques) == {sum(1 << v for v in c) for c in maximal}
            witness, _ = minimum_transversal(cliques, node_limit=10_000)
            assert witness.bit_count() == expected and all(witness & c for c in cliques)
            checked += 1
    print(f"Independent exhaustive comparison: {checked:,} K4-free graphs; {excluded:,} K4 graphs rejected.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path, nargs="?", help='JSON: {"n": 3, "edges": [[0, 1], [1, 2]]}')
    parser.add_argument("--node-limit", type=int, default=200_000)
    parser.add_argument("--self-check", type=int, choices=range(7), metavar="N")
    args = parser.parse_args()
    if args.self_check is not None:
        verify_small_graphs(args.self_check)
        return
    if args.graph is None or args.node_limit < 1:
        parser.error("supply a graph and a positive node limit")

    try:
        data = json.loads(args.graph.read_text())
        n = data["n"]
        if type(n) is not int or not 0 <= n <= 100:
            raise ValueError("n must be an integer in [0, 100]")
        edges = set()
        for pair in data["edges"]:
            u, v = pair
            if any(type(w) is not int or not 0 <= w < n for w in pair) or u == v:
                raise ValueError(f"invalid edge: {pair}")
            edges.add(tuple(sorted((u, v))))
        cliques = maximal_cliques(n, edges)
        witness, visited = minimum_transversal(cliques, args.node_limit)
    except (OSError, KeyError, TypeError, ValueError, TimeoutError) as error:
        parser.exit(2, f"{error}\n")

    print(json.dumps({
        "n": n,
        "edge_count": len(edges),
        "maximal_clique_count": len(cliques),
        "tau": witness.bit_count(),
        "beta": n - witness.bit_count(),
        "minimum_transversal": [bit.bit_length() - 1 for bit in bits(witness)],
        "search_nodes": visited,
    }, indent=2))


if __name__ == "__main__":
    main()
