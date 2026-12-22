"""Exact free-suffix formula and finite independent path checks. No randomness."""

from itertools import product
from functools import cache
from npc3_prefix import R, cells
from npc2_certify import Q


def psi(trees, n):
    # One list per scenario. (left endpoint rank, right endpoint rank, remaining budget).
    end = trees[0][-1][1]
    for row in trees:
        assert row[0][0] == 0 and row[-1][1] == end
        assert all(a < b for a, b, r in row)
        assert all(a[1] == b[0] for a, b in zip(row, row[1:]))
    live = [
        all(any(a <= i < b and r >= 0 for a, b, r in row) for row in trees)
        for i in range(end)
    ]
    base = sum(x and (not i or not live[i - 1]) for i, x in enumerate(live))
    gaps = 0
    cuts = set()
    for row in trees:
        for a, b, r in row:
            if 0 <= r < 3 * n and any(live[a:b]):
                gaps += R(n, r) - 1
                if a > 0 and live[a - 1] and live[a]:
                    cuts.add(a)
    return base, gaps, len(cuts)


@cache
def weights(n):
    return tuple(map(sum, product((3, 2, 1, 0), repeat=n)))


def dp(trees, n):
    # At each elementary interval choose a first tuple of suffix ranks.
    # Unchanged coordinates may only advance. New cells start anywhere.
    # Within an interval, retain all possible exit positions.
    v = weights(n)
    nodes = list(product(range(len(v)), repeat=len(trees)))
    old = {}
    previous = {}
    for t in range(trees[0][-1][1]):
        now = [next((a, b, r) for a, b, r in row if a <= t < b) for row in trees]
        table = {}
        for u in nodes:
            good = all(v[j] <= z[2] for j, z in zip(u, now))
            best = int(good) if not old else -1
            for w, (score, bit) in old.items():
                if all(a == t or j <= i for (a, b, r), j, i in zip(now, w, u)):
                    best = max(best, score + int(good and not bit))
            for j, i in enumerate(u):
                if i:
                    score, bit = table[u[:j] + (i - 1,) + u[j + 1 :]]
                    best = max(best, score + int(good and not bit))
            table[u] = best, good
        old = table
    return max(x for x, b in old.values())


def small():
    count = 0

    # All coarsenings of a three-piece axis for two scenarios.
    def partitions():
        for x, y in product([0, 1], repeat=2):
            z = [0] + [j for j, b in enumerate((x, y), 1) if b] + [3]
            for budgets in product((-1, 0, 3), repeat=len(z) - 1):
                yield list(zip(z, z[1:], budgets))

    for pair in product(list(partitions()), repeat=2):
        assert sum(psi(pair, 1)) == dp(pair, 1)
        count += 1
    print("n=1 pairs checked:", count)
    # n=2, asynchronous pair. First scenario stays in the same cell.
    count = 0
    for b, c, d in product((-1, 0, 2, 6), repeat=3):
        pair = [[(0, 2, b)], [(0, 1, c), (1, 2, d)]]
        assert sum(psi(pair, 2)) == dp(pair, 2)
        count += 1
    print("n=2 pairs checked:", count)
    pair = [[(0, 2, 2)], [(0, 1, 6), (1, 2, 7)]]
    reset = [[(0, 1, 2), (1, 2, 2)], pair[1]]
    print("toy: actual, artificial reset", dp(pair, 2), sum(psi(reset, 2)))


def example():
    raw = []
    for j in [7, 10, 13]:
        rows = list(cells(5, (Q(j, 10),) * 2))[-1][1]
        raw.append([(t[0], 7 - sum(t[-1])) for t in rows])
    # Shared first-step boundaries use identical calculation in every scenario.
    common = set.intersection(*[{a for a, r in row} for row in raw])
    first = next(cells(1))[1]
    assert common == {t[0] for t in first}
    starts = [a for row in raw for a, r in row if a not in common] + list(common)
    starts.sort()
    assert all(x[1] < y[0] for x, y in zip(starts, starts[1:]))
    assert starts[-1][1] < 417 * 10**24
    trees = []
    for row in raw:
        ranks = [starts.index(a) for a, r in row] + [len(starts)]
        trees.append([(a, b, r) for a, b, (_, r) in zip(ranks, ranks[1:], row)])
    assert all(r == 5 for row in trees for a, b, r in row)
    result = psi(trees, 6)
    print(
        "NPC prefix sizes, overlay, local R:",
        list(map(len, trees)),
        len(starts),
        R(6, 5),
    )
    print("base, gaps, cuts, total:", result, sum(result))
    assert sum(result) == 2406
    assert len(starts) * (1 + 3 * (R(6, 5) - 1)) == 3606


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    small()
    example()
