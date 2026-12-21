"""Exact integer / rational NPC test primitives. Python >= 3.10. No dependencies."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise, product
from math import factorial, lcm
from pathlib import Path

BASE = Path(__file__).resolve().parent
S = list(product((-1, 0, 1), repeat=3))


def coeff(s):
    return tuple(3 * a - sum(s) for a in s)


V = [
    (coeff(s), coeff(tuple(map(abs, s))), [p for p in range(3) if not s[p]]) for s in S
]
adj = [
    [
        (sum(abs(a - b) for a, b in zip(u, s)), r)
        for r, u in enumerate(S)
        if max(abs(a - b) for a, b in zip(u, s)) <= 1
    ]
    for s in S
]


def atan(q):
    return sum(Q((-1) ** j, (2 * j + 1) * q ** (2 * j + 1)) for j in range(35))


pi = 16 * atan(5) - 4 * atan(239)
H = 10**24


@lru_cache(None)
def sine(t):
    t = t % 6000
    if t > 3000:
        return -sine(6000 - t)
    if t > 1500:
        return sine(3000 - t)
    a = round(pi * Q(t, 3000) * 10**38)
    # degree 65 Taylor series at the rational t*pi/3000
    val = sum(
        Q((-1) ** j * a ** (2 * j + 1), 10 ** (38 * (2 * j + 1)) * factorial(2 * j + 1))
        for j in range(33)
    )
    return round(val * H)


@lru_cache(None)
def phase(k):
    a, b = sine(3 * k), sine(3 * k - 2000)
    return (a, b, -a - b)


G = H * 100 * 2449491


@lru_cache(None)
def grid(k):
    return tuple(a * 816497 * 2449491 for a in phase(k))


@lru_cache(None)
def ref(k):
    return tuple(a * 200000000 * 100 for a in phase(k))


# A state (i,d,D,s) represents currents i/D and imbalance d/D.
def init(k=0):
    return (ref(k), 0, G, 13)


def step(z, k, s, ratio=Q(1)):
    i, d, D, _ = z
    c, e, zeros = V[s]
    p, q = ratio.denominator, 1378 * ratio.numerator
    fac = lcm(30 * q, 44)
    g = grid(k)
    nxt = tuple(
        fac * i[j]
        + (fac // (30 * q))
        * p
        * (30 * g[j] * (D // G) - 3 * i[j] - 5 * (18000 * D * c[j] + d * e[j]))
        for j in range(3)
    )
    return nxt, fac * d - (fac // 44) * sum(i[j] for j in zeros), fac * D, s


def choices(z, k):
    w = step(z, k, z[3])
    targets = ref(k + 2)
    good = {}
    back = []
    for m, t in adj[z[3]]:
        i, d, D, _ = step(w, k + 1, t)
        I = sum((i[j] - targets[j] * (D // G)) ** 2 for j in range(3))
        F = I + 3 * d * d
        back.append((3 * F + 5 * m * D * D, t, m))
        if I <= 225 * D * D and abs(d) <= 8 * D:
            good[m] = min(good.get(m, (F, t)), (F, t))
    if not good:
        _, s, m = min(back)
        return [(Q(0), m, s)], True
    best = min(good.values())[0]
    entries = []
    top = None
    for m, (F, t) in sorted(good.items()):
        if top is None or F < top:
            entries.append((Q(F - best, 10000 * D * D), m, t))
            top = F
    return entries[::-1], False


def route(x, ratios, start=0):
    z = init(start)
    word = []
    moves = []
    empty = 0
    for k, L in enumerate(ratios, start):
        c, fb = choices(z, k)
        _, m, t = max(a for a in c if a[0] <= x)
        w = step(z, k, z[3], L)
        z = (*w[:3], t)
        word.append(t)
        moves.append(m)
        empty += fb
    return tuple(word), tuple(moves), empty


CAP = Q(417, 10000)
X = Q("0.002195439342265385")


def cells(n, start=0):
    # [lo,hi) with None meaning through CAP inclusive
    rows = [(Q(0), None, init(start), (), (), 0)]
    for k in range(start, start + n):
        out = []
        for lo, hi, z, word, moves, empty in rows:
            choices0, fb = choices(z, k)
            w = step(z, k, z[3])
            for j, (a, m, t) in enumerate(choices0):
                left = max(a, lo)
                right = hi
                if j + 1 < len(choices0):
                    b = choices0[j + 1][0]
                    right = b if hi is None else min(b, hi)
                if left <= CAP and (right is None or left < right):
                    out.append(
                        (
                            left,
                            right,
                            (*w[:3], t),
                            word + (t,),
                            moves + (m,),
                            empty + fb,
                        )
                    )
        rows = out
        assert rows[0][0] == 0 and rows[-1][1] is None
        assert all(p[1] == q[0] for p, q in pairwise(rows))
        assert len({r[3] for r in rows}) == len(rows)
        yield rows
