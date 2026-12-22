"""Continuous inductance outer approximation, scaled epsilon X=10000*H*x."""

from npc2_certify import H, Q, signal, stepI, one, adj, sub, sq, total, mul, add
from npc3_prefix import R, cells, runs
from functools import lru_cache

signal = lru_cache(None)(signal)


def children(i, d, s, k, lo, hi):
    i1, d1 = stepI(i, d, k, s, one)
    poss = []
    sure = []
    fb = []
    for m, t in adj[s]:
        y, z = stepI(i1, d1, k + 1, t, one)
        I = total(sq(sub(a, b)) for a, b in zip(y, signal(k + 2)))
        D = sq(z)
        a, b = add(I, mul(D, 3))
        fb.append((m, t, 3 * a + 5 * m * H, 3 * b + 5 * m * H))
        if I[0] > 225 * H or D[0] > 64 * H:
            continue
        poss.append((m, t, a, b))
        if I[1] <= 225 * H and D[1] <= 64 * H:
            sure.append(poss[-1])
    if not sure:
        fmax = min(b for j, u, a, b in fb)
        for m, t, a, b in fb:
            if a <= fmax:
                yield m, t, lo, hi
    if not poss:
        return
    low = min(a for j, u, a, b in poss)
    high = min((b for j, u, a, b in sure), default=417 * H)
    for m, t, a, b in poss:
        if any(j == m and g < a for j, u, f, g in sure):
            continue
        L = max(lo, a - high)
        U = min([hi] + [g - low - 1 for j, u, f, g in sure if j < m])
        # integer bins floor(X). For X<z with integer z, floor(X)<=z-1.
        if L <= U:
            yield m, t, L, U


def outer(box, n=5, lo=0, hi=417 * H):
    states = [(signal(0), (0, 0), 13, lo, hi, "")]
    for k in range(n):
        todo = []
        for i, d, s, l, r, u in states:
            y, z = stepI(i, d, k, s, box)
            kids = list(children(i, d, s, k, l, r))
            for m, t, L, U in kids:
                todo.append((y, z, t, L, U, u + str(m)))
        states = todo
        assert 0 < len(states) < 100000
    return [(l, r, u) for i, d, s, l, r, u in states]


def boxes(q, n=5):
    words = set()
    for k in range(q):
        l = Q(7, 10) + Q(3 * k, 5 * q)
        r = Q(7, 10) + Q(3 * (k + 1), 5 * q)
        words.update(u for _, _, u in outer((l, r), n))
    return sorted(words, reverse=True)


def inspect_box(l, r, d=0):
    trial = outer((l, r), 11)
    limits = [(0, 417 * H), (98 * H // 10, 17 * H), (28 * H, 417 * H)]
    vec = [
        sorted({u for x, y, u in trial if x <= b and y >= a}, reverse=True)
        for a, b in limits
    ]
    nums = [runs([sum(map(int, x)) <= 7 for x in v]) for v in vec]
    if nums[0] <= 2 and max(nums[1:]) <= 1:
        yield l, r, d, nums, vec[0]
        return
    assert d < 10, (l, r, nums)
    m = (l + r) / 2
    yield from inspect_box(l, m, d + 1)
    yield from inspect_box(m, r, d + 1)


def excluded(j, a, b):
    # Cover the *whole* closed epsilon test interval by strict failure.
    row = list(cells(11, (Q(j, 10),) * 2))[-1][1]
    vals = [sum(t[-1]) for t in row if t[0][0] <= b and (t[1] is None or t[1][1] > a)]
    assert vals and min(vals) > 7
    print(
        "Excluded: ell/0.1, eps endpoints x 1e5, min count:",
        j,
        a // (H // 10),
        b // (H // 10),
        min(vals),
    )


def short_certificate():
    from npc3_robust import short

    short()
    excluded(13, 0, 98 * H // 10)
    excluded(11, 17 * H, 28 * H)
    results = []
    for k in range(64):
        a = Q(7, 10) + Q(3 * k, 320)
        results.extend(inspect_box(a, a + Q(3, 320)))
        for j in (140, 320, 4170):
            X = j * H // 10
            possible = outer((a, a + Q(3, 320)), 11, X, X)
            assert all(sum(map(int, u)) <= 7 for l, r, u in possible)
    assert results[0][0] == Q(7, 10) and results[-1][1] == Q(13, 10)
    assert all(x[1] == y[0] for x, y in zip(results, results[1:]))
    assert all(a < b for a, b, *_ in results)
    print(
        "ell cover size, max additional depth, max runs (whole,left,right):",
        len(results),
        max(x[2] for x in results),
        [max(x[3][i] for x in results) for i in range(3)],
    )
    print("nominal and robust components: 2, 2")
    print("robust inclusion: [0.00099,0.0014] and [0.0032,0.0417]")
    print("k=5 pooled word cover:", boxes(64))
    # Full original coefficient table independent of scenario, d=3.
    from functools import cache

    coeff = cache(R)
    G = max(
        sum(coeff(1989, 1777 - sum(map(int, u))) for u in row[-1]) for row in results
    )
    print(
        "N=2000 B=1777 uniform single-ell G11/R:", format(G / coeff(2000, 1777), ".12g")
    )
    assert 0 < G < coeff(2000, 1777)


def long_boxes():
    from npc2_certify import proof

    for x, j, power in [(3000, 7, 9), (3000, 10, 9), (3000, 13, 9), (2020, 10, 11)]:
        a = Q(j, 10)
        radius = Q(1, 10**power)
        box = (max(a - radius, Q(7, 10)), min(a + radius, Q(13, 10)))
        result = proof(Q(x, 10**6), [box] * 2000, radius)
        assert result
        word, m = result
        assert len(word) == len(m) == 2000
        print(
            "micro-x, ell/0.1, radius exponent, decision, gate:",
            x,
            j,
            power,
            sum(m),
            sum(m[:-1]),
            flush=True,
        )
        if x == 3000:
            assert sum(m) <= 1777
        else:
            assert sum(m[:-1]) > 1777


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    short_certificate()
    long_boxes()
