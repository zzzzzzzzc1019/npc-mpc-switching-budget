"""Exact tests of the sharp finite-scenario bound, independent of NPC dynamics."""
from fractions import Fraction as F
from itertools import groupby, product


def coeff(n, b, d):
    poly = [1] * d
    for _ in range(n - 1):
        out = [0] * (len(poly) + d)
        for i, c in enumerate(poly):
            for j in range(d + 1):
                out[i + j] += c
        poly = out
    return poly[b]


def trajectory(x, a, h, q, n):
    total = 0
    for _ in range(n):
        step = (h - a) / q
        digit = sum(a + j * step > x for j in range(1, q))
        total += digit
        a = a + (q - 1 - digit) * step
        h = a + step
    return total


def count(bits):
    return sum(k for k, _g in groupby(bits))


def test():
    # Test all budgets. Exact endpoints include ties and saturation.
    checks = 0
    for d in range(1, 5):
        q = d + 1
        for n in range(1, 5):
            size = q**n
            costs = [sum(w) for w in product(range(d, -1, -1), repeat=n)]
            assert costs == [
                trajectory(F(j, size), F(0), F(1), q, n) for j in range(size)
            ]
            for b in range(d * n):
                r = coeff(n, b, d)
                assert r == count(k <= b for k in costs)
                t = next(i for i, c in enumerate(costs) if c <= b)
                y = F(2 * t + 1, 2 * size)
                states = []
                endpoints = {F(0), F(1)}
                for p in range(1, 4):
                    width = F(1, (4 * size) ** (p - 1))
                    a = -width * y
                    states.append((a, a + width))
                    endpoints.update(
                        a + width * F(i, size) for i in range(t + 1, size + 1)
                    )
                    pieces = count(
                        all(trajectory(x, l, h, q, n) <= b for l, h in states)
                        for x in sorted(endpoints)
                    )
                    assert pieces == 1 + p * (r - 1), (d, n, b, p, pieces)
                    checks += 1
    print("Sharp finite-scenario constructions, exact cases:", checks)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not use -O")
    test()
