"""Checks for the prefix-conditioned bound. Run at repository root with assertions."""

from itertools import product
from functools import cache
from npc3_prefix import R, cells, runs
from npc2_check import cells as rational


@cache
def coeff(n, b):
    return R(n, b)


def bound(n, blocks):
    total = merged = 0
    prior = False
    for row in blocks:
        live = min(row) >= 0
        if live:
            total += 1 + sum(coeff(n, b) - 1 for b in row)
        merged += int(prior and min(row) >= 3 * n)
        prior = live
    return total, total - merged


@cache
def grid(n, row):
    # Independent DP over all interleavings of complete suffix lists.
    weights = [sum(u) for u in product((3, 2, 1, 0), repeat=n)]
    dp = {}
    for ix in product(range(len(weights)), repeat=len(row)):
        ok = all(weights[i] <= b for i, b in zip(ix, row))
        scores = []
        for j, v in enumerate(ix):
            if v:
                count, last = dp[ix[:j] + (v - 1,) + ix[j + 1 :]]
                scores.append(count + int(ok and not last))
        dp[ix] = max(scores, default=int(ok)), ok
    return dp[ix][0], dp[(0,) * len(row)][1], dp[ix][1]


def checks():
    cases = 0
    for p, n in [(1, 0), (2, 0), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2)]:
        rows = list(product(range(-1, 3 * n + 1), repeat=p))
        for a, b in product(rows, repeat=2):
            u, _, end = grid(n, a)
            v, start, _ = grid(n, b)
            assert bound(n, (a, b))[1] == u + v - int(end and start)
            cases += 1
    print("ordered residual-budget pairs checked:", cases)


def nominal():
    ref = rational(50)
    for k, rows in cells(50):
        refrows = next(ref)
        words = [r[-1] for r in rows]
        assert words == [r[4] for r in refrows]
        if k in (1, 5, 11, 20, 35, 49, 50):
            print(
                "depth, words, histories with fallback:",
                k,
                len(rows),
                sum(bool(r[-1]) for r in refrows),
            )
        if k == 5:
            assert words == [
                tuple(map(int, w)) for w in ("20000", "11000", "10100", "02000")
            ]
            assert bound(6, [(7 - sum(w),) for w in words]) == (804, 804)
            assert R(11, 7) == 15597
        if k == 11:
            bits = [sum(w) <= 7 for w in words]
            assert runs(bits) == 2 and len(words) == 15
            print("N=11 B=7 exact nominal runs:", runs(bits))
            for i, (r, bit) in enumerate(zip(rows, bits)):
                if i == 0 or bits[i - 1] != bit:
                    print("left boundary x 1e28, feasible:", r[0], bit)
        if k in (35, 49, 50):
            for budget in (30, 54):
                print(
                    "N=50, k, B, (sum, corrected):",
                    k,
                    budget,
                    bound(50 - k, [(budget - sum(w),) for w in words]),
                )
    assert len(words) == 99 and bound(0, [(54 - sum(w),) for w in words]) == (99, 1)
    # Independent coefficient check by convolution.
    g = [1, 1, 1]
    for k in range(1, 2001):
        if k == 1950:
            tail = g
        if k == 2000:
            break
        v = [0, 0, 0] + g + [0, 0, 0]
        g = [v[j] + v[j + 1] + v[j + 2] + v[j + 3] for j in range(len(g) + 3)]
    a = g[1777]
    b = sum(tail[1777 - sum(w)] for w in words)
    assert a == R(2000, 1777) and (b, b) == bound(
        1950, [(1777 - sum(w),) for w in words]
    )
    print(
        "N=2000 B=1777 digits R, digits G50, G50/R:",
        len(str(a)),
        len(str(b)),
        format(b / a, ".12g"),
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    checks()
    nominal()
