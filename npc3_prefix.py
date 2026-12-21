"""Certified threshold order on the full nominal epsilon axis. No sampling of epsilon.
Abort on unresolved eligibility, active score ties or endpoint order.
Uses integer interval primitives from v0.2.0. Python >=3.10, keep assertions on.
"""

from npc2_certify import H, signal, stepI, one, adj, sub, sq, total, mul, add

from math import comb

CAP = (417 * H, 417 * H)


def ordered(a, b):
    if a[1] < b[0]:
        return -1
    if a[0] > b[1]:
        return 1
    if a[0] == a[1] == b[0] == b[1]:
        return 0
    raise ArithmeticError(("indistinguishable boundaries", a, b))


def split(node, k, ratio=one):
    L, R, i, d, s, word = node
    i1, d1 = stepI(i, d, k, s, one)
    eligible = []
    backup = []
    for m, t in adj[s]:
        i2, d2 = stepI(i1, d1, k + 1, t, one)
        I = total(sq(sub(a, b)) for a, b in zip(i2, signal(k + 2)))
        D = sq(d2)
        backup.append((add(mul(add(I, mul(D, 3)), 3), (5 * m * H, 5 * m * H)), m, t))
        if I[0] > 225 * H or D[0] > 64 * H:
            continue
        assert I[1] <= 225 * H and D[1] <= 64 * H, ("eligibility", word, m, t)
        eligible.append((add(I, mul(D, 3)), m, t))
    if not eligible:
        val, j, v = min(backup)
        assert all(t == v or val[1] < f[0] for f, m, t in backup), (
            "fallback tie",
            word,
        )
        i0, d0 = stepI(i, d, k, s, ratio)
        return [(L, R, i0, d0, v, word + (j,))]
    best = tuple(min(f[j] for f, m, t in eligible) for j in (0, 1))
    i0, d0 = stepI(i, d, k, s, ratio)
    limit = R
    kids = []
    for j in range(4):
        layer = [(f, t) for f, m, t in eligible if m == j]
        if not layer:
            continue
        val, v = min(layer)
        layer_min = tuple(min(f[p] for f, t in layer) for p in (0, 1))
        if all(m == j or layer_min[1] < f[0] for f, m, t in eligible):
            threshold = (0, 0)
        else:
            threshold = tuple(max(0, z) for z in sub(layer_min, best))
        a = threshold if ordered(threshold, L) > 0 else L
        if limit is None:
            keep = ordered(a, CAP) <= 0
        else:
            keep = ordered(a, limit) < 0
        if keep:
            assert all(t == v or val[1] < f[0] for f, t in layer), (
                "active tie",
                word,
                j,
                layer,
            )
            kids.append((a, limit, i0, d0, v, word + (j,)))
            limit = a
            if a == L:
                break
    assert kids and limit == L
    return kids[::-1]


def R(n, b):
    if b < 0:
        return 0
    if b >= 3 * n:
        return 1

    def part(v):
        return sum(
            (-1) ** j * comb(n - 1, j) * comb(n - 1 + v - 4 * j, n - 1)
            for j in range(v // 4 + 1)
        )

    return part(b) - part(b - 3)


def runs(bits):
    return sum(b and (i == 0 or not bits[i - 1]) for i, b in enumerate(bits))


def cells(n, ratio=one):
    r = [((0, 0), None, signal(0), (0, 0), 13, ())]
    for k in range(n):
        r = [v for u in r for v in split(u, k, ratio)]
        assert r[0][0] == (0, 0) and r[-1][1] is None
        assert all(a[1] == b[0] and a[-1] > b[-1] for a, b in zip(r, r[1:]))
        yield k + 1, r
