# A certified circulant census for Erdős problem 151

**Yenalda, with ChatGPT (OpenAI Codex).** 27 November 2026.

Yenalda directed the research and set the publication criteria. ChatGPT (OpenAI Codex) implemented the census, wrote a separate witness checker and drafted the note. A separate Codex agent reviewed the code, checked the literature, and reproduced the two new order-specific bounds and their sharpness.

This is a reproducible computational study of a restricted family. The [prior-work comparison](#relation-to-prior-work) identifies the bounds already implied by circulant Ramsey numbers and the earlier exclusion at order 40. Priority for the remaining conclusions is unestablished.

Let $\beta(G)$ be the largest size of a vertex set that contains no inclusion-maximal clique of size at least two. The complement of such a set meets every such clique, so the clique transversal number is $|V(G)|-\beta(G)$.

**Result.** Among $K_4$-free circulant graphs on $n$ vertices, the minimum of $\beta(G)$ is 10 at $n\in\{37,40,41,43\}$ and 11 at $n=47$. If the graph contains a triangle, then $\beta(G)\ge11$ at the first four orders, and $\beta(G)\ge12$ at order 47. For 37, 41, 43 and 47, the result also holds among vertex-transitive graphs of the stated orders. The general $K_4$-free problem remains open.

| Order | Nonempty distance sets checked | $K_4$ witnesses | Free sets above the minimum | Cases attaining the minimum | One distance set attaining it |
| ---: | ---: | ---: | ---: | ---: | --- |
| 37 | 131,072 | 125,108 | 5,925 | 39 | $\{1,6,8,11\}$ |
| 40 | 1,048,575 | 1,010,045 | 38,434 | 96 | $\{5,7,8,9,11\}$ |
| 41 | 524,288 | 508,859 | 15,413 | 16 | $\{1,3,5,7,16\}$ |
| 43 | 1,048,576 | 1,023,649 | 24,922 | 5 | $\{1,4,6,15,17\}$ |
| 47 | 4,194,304 | 4,130,952 | 63,347 | 5 | $\{1,3,5,12,19\}$ |

The table counts 6,946,815 distance sets. Several distance sets can represent isomorphic graphs.

## Coverage and verification

A circulant on $n$ vertices has vertex set $\mathbb Z/n\mathbb Z$ and edge $uv$ whenever the cyclic distance from $u$ to $v$ belongs to a chosen set $D\subseteq\{1,\ldots,\lfloor n/2\rfloor\}$. The empty choice has no edges and $\beta(G)=n$. At order 40 the census checks all nonempty $D$. When $n$ is prime, multiplication by the inverse of any nonzero distance in $D$ renames the graph so that the new distance set contains 1. Checking precisely those sets covers all nonempty circulants at prime order. Every vertex-transitive graph on a prime number $p$ of vertices is circulant, since orbit–stabilizer and Cauchy's theorem give a graph automorphism of order $p$. As a permutation of $p$ vertices it is a $p$-cycle.

In a $K_4$-free graph, the inclusion-maximal cliques of size at least two are the triangles and the edges lying in no triangle. The [C program](search_circulant.c) supplies a $K_4$ or a free set at each target. The [Python verifier](verify_circulant.py) reads exactly one eight-byte word per prescribed distance set and reconstructs adjacency from its defining formula. It checks the six edges of every $K_4$ witness or the absence from the proposed set of triangles and edges lying in no triangle. These checks depend only on the distance set and the supplied witness. A zero certificate for the larger target leaves the case unresolved at this stage.

The lower target has a valid witness in every case. For each zero in the higher-target census, the [second verifier](verify_extremal.py) enumerates all triples to check triangle-freeness and checks the absence of an independent set at the higher target. It suffices to enumerate independent sets containing vertex zero, since a cyclic translation sends any vertex there. In a triangle-free graph, a free set is exactly an independent set. This resolves every zero at the higher target and proves the sharpness and the strict improvement when a triangle is present.

## Relation to prior work

Erdős problem 151 asks whether $\beta(G)\ge H(n)$ for all graphs, where $H(n)$ is the minimum independence number of a triangle-free graph on $n$ vertices. The $K_4$-free variant appears verbatim in [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/151.lean) and is traced to [Erdős–Gallai–Tuza](https://doi.org/10.1016/0012-365X%2892%2990681-5). A triangle-free graph on 46 vertices with independence number at most ten exists by [Exoo’s construction](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v20i1p68). Induced subgraphs give $H(n)\le10$ at the first four orders. Adding an isolated vertex gives $H(47)\le11$. Thus the checked classes satisfy the conjectured inequality without assuming it or requiring exact ordinary Ramsey numbers.

- **Triangle-free inputs.** The values $R_C(3,10)=39$ and $R_C(3,11)=46$ in Table 8 already guarantee independence number at least 10 at orders 40, 41 and 43, and at least 11 at order 47. Those lower bounds are reproduced here. The first value does not imply an order-37 lower bound of 10, because circulant Ramsey colorings are not monotone in graph order. [Coniglio–Furini–Ljubić–San Segundo–Thüerauf–Traversi](https://arxiv.org/pdf/2608.18769)
- **Order 40 and prior searches.** Hassan, Radziszowski and Van Overberghe earlier excluded $(3,3)$ edge-arrowing in vertex-transitive $J_5$-free graphs of order 40. A $K_4$-free circulant is within that class because $J_5$ contains $K_4$. In an edge coloring with no monochromatic triangle, the red edges together with all edges belonging to no triangle form a triangle-free spanning graph whose edge set meets every maximal clique of size at least two. Its independent sets give $\beta(G)\ge H(40)$. This already rules out an Erdős counterexample at order 40. Erdős Problem a Day also reports a partial search of circulants at orders 40 and 41. [Hassan–Radziszowski–Van Overberghe, §4.6.2](https://arxiv.org/pdf/2605.16542) · [Erdős Problem a Day](https://erdosproblemaday.com/day/151-k10-the-shape-of-a-counterexample)
- **Order 37 and the distinction between bounds.** A reported proof through order 39 would imply the Erdős inequality at order 37, where $H(37)=9$. The order-37 guarantees of 10 overall and 11 when there is a triangle are stronger statements for circulants. The targeted search did not locate the same census or the same triangle-specific thresholds, and we make no priority claim. [Reported proof](https://github.com/edisonymy/erdos-lean-research/issues/4) · [Li–Duggan–Bright–Ganesh](https://www.ijcai.org/proceedings/2025/292) · [Angeltveit](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v32i4p30)

## Reproduce

Use Python 3.10 or later, a C compiler supporting GCC-style bit intrinsics, and a POSIX shell. From the directory containing the source files, run both commands with a new output directory. Both runs generate certificates, replay them separately, and write audits with SHA-256 hashes.

```sh
python3 -B test_replay.py
sh run_census.sh reproduced
sh run_more.sh reproduced
```

[Lean](FreeSet.lean) checks the mathematical implication used by the free-set test. The census and exact independent-set exclusions are replayed in Python. The two verification routes are described above so that the finite argument can be checked without trusting the search implementation or any model's output.
