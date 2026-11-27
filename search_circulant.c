#include <errno.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* One little-endian uint64 per distance set, in increasing order. At prime
 * order, only sets containing distance 1 are needed, up to multiplication.
 * Bit 63 marks a four-clique; otherwise the word marks a free vertex set.
 * Zero records an unresolved case, whether or not the budget was exhausted. */
static const uint64_t k4_tag = UINT64_C(1) << 63;

struct graph {
    uint64_t neighbors[63];
    uint64_t lone[63];
    uint64_t nodes_left;
};

static unsigned first(uint64_t mask) { return (unsigned)__builtin_ctzll(mask); }
static unsigned size(uint64_t mask) { return (unsigned)__builtin_popcountll(mask); }
static uint64_t bit(unsigned i) { return UINT64_C(1) << i; }

static uint64_t rotate(uint64_t mask, unsigned v, unsigned n) {
    uint64_t all = bit(n) - 1;
    return ((mask << v) | (mask >> (n - v))) & all;
}

static uint64_t four_clique(const struct graph *g) {
    uint64_t neighbors = g->neighbors[0];
    for (uint64_t rest = neighbors; rest; rest &= rest - 1) {
        unsigned u = first(rest);
        uint64_t link = (rest & (rest - 1)) & g->neighbors[u];
        for (uint64_t later = link; later; later &= later - 1) {
            unsigned v = first(later);
            uint64_t options = (later & (later - 1)) & g->neighbors[v];
            if (options) return k4_tag | 1 | bit(u) | bit(v) | bit(first(options));
        }
    }
    return 0;
}

static uint64_t free_set(struct graph *g, uint64_t chosen, uint64_t options, unsigned need) {
    if (need == 0) return chosen;
    if (g->nodes_left == 0) return 0;
    --g->nodes_left;

    while (size(options) >= need && g->nodes_left > 0) {
        unsigned v = first(options);
        options ^= bit(v);
        uint64_t next = options & ~g->lone[v];
        for (uint64_t adjacent = chosen & g->neighbors[v]; adjacent; adjacent &= adjacent - 1)
            next &= ~(g->neighbors[v] & g->neighbors[first(adjacent)]);
        uint64_t result = free_set(g, chosen | bit(v), next, need - 1);
        if (result) return result;
    }
    return 0;
}

static uint64_t solve(unsigned n, unsigned target, uint64_t distances, uint64_t budget) {
    struct graph g = {0};
    g.nodes_left = budget;
    uint64_t neighborhood = 0;
    for (unsigned d = 1; d <= n / 2; ++d)
        if (distances & bit(d - 1)) neighborhood |= bit(d) | bit(n - d);
    for (unsigned v = 0; v < n; ++v) g.neighbors[v] = rotate(neighborhood, v, n);

    uint64_t clique = four_clique(&g);
    if (clique) return clique;

    uint64_t lone = 0;
    for (uint64_t rest = neighborhood; rest; rest &= rest - 1) {
        unsigned v = first(rest);
        if (!(neighborhood & g.neighbors[v])) lone |= bit(v);
    }
    for (unsigned v = 0; v < n; ++v) g.lone[v] = rotate(lone, v, n);
    uint64_t options = (bit(n) - 1) & ~UINT64_C(1) & ~lone;
    return free_set(&g, 1, options, target - 1);
}

static int write_word(FILE *out, uint64_t value) {
    unsigned char bytes[8];
    for (unsigned j = 0; j < 8; ++j) bytes[j] = (unsigned char)(value >> (8 * j));
    return fwrite(bytes, 1, sizeof bytes, out) == sizeof bytes;
}

static uint64_t argument(const char *text) {
    errno = 0;
    char *end = NULL;
    uint64_t value = strtoull(text, &end, 10);
    if (errno || end == text || *end || text[0] == '-') return 0;
    return value;
}

static int prime(uint64_t n) {
    if (n < 2) return 0;
    for (uint64_t d = 2; d * d <= n; ++d) if (n % d == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    uint64_t n = argc == 5 ? argument(argv[1]) : 0;
    uint64_t target = argc == 5 ? argument(argv[2]) : 0;
    uint64_t budget = argc == 5 ? argument(argv[3]) : 0;
    if (n < 3 || n > 47 || (n != 40 && !prime(n)) || target < 1 || target > n || !budget) {
        fprintf(stderr, "usage: %s ORDER_40_OR_ODD_PRIME_UP_TO_47 TARGET NODE_BUDGET OUTPUT\n", argv[0]);
        return 2;
    }
    FILE *out = fopen(argv[4], "wb");
    if (!out) { perror("certificate output"); return 2; }
    unsigned step = n == 40 ? 1 : 2;
    for (uint64_t mask = 1; mask < bit((unsigned)n / 2); mask += step) {
        uint64_t witness = solve((unsigned)n, (unsigned)target, mask, budget);
        if (!write_word(out, witness)) {
            perror("certificate output");
            fclose(out);
            return 2;
        }
    }
    if (fclose(out)) { perror("certificate output"); return 2; }
    return 0;
}
