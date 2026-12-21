"""Outward integer intervals for the exact sine model, for 0 <= k <= 2001."""

from itertools import product

from npc2_check import H, Q, V, X, adj, factorial, phase, pi, route


# closed intervals at unit 1/H
def up(a, b):
    return -((-a) // b)


def add(A, B):
    return A[0] + B[0], A[1] + B[1]


def sub(A, B):
    return A[0] - B[1], A[1] - B[0]


def mul(A, n, q=1):
    l, h = sorted([n * A[0], n * A[1]])
    return l // q, up(h, q)


def times(A, B):
    v = [a * b for a in A for b in B]
    return min(v) // H, up(max(v), H)


def sq(A):
    a, b = A
    return (0 if a <= 0 <= b else min(a * a, b * b) // H), up(max(a * a, b * b), H)


def total(X):
    s = (0, 0)
    for v in X:
        s = add(s, v)
    return s


def span(a, b):
    return mul((H, H), a.numerator, a.denominator)[0], mul(
        (H, H), b.numerator, b.denominator
    )[1]


def signal(k, voltage=False):
    assert 0 <= k <= 2001
    # Machin identity + alternating series for atan, Lipschitz sine and Taylor remainder.
    # Two rounded components within 1/H each, third by exact zero sum.
    assert 16 * Q(1, 71 * 5**71) + 4 * Q(1, 71 * 239**71) < Q(1, 10**48)
    assert abs(pi) < Q(22, 7) and Q(3**66, factorial(66)) < Q(1, 10**50)
    a, b = (816497, 100) if voltage else (200000000, 2449491)
    return tuple(mul((t - 2, t + 2), a, b) for t in phase(k))


def stepI(i, d, k, s, lr):
    c, e, zero = V[s]
    grid = signal(k, True)
    alpha = span(1 / (1378 * lr[1]), 1 / (1378 * lr[0]))
    cur = []
    for p in range(3):
        pole = add(mul((H, H), 3000 * c[p]), mul(d, e[p], 6))
        b = sub(sub(grid[p], mul(i[p], 1, 10)), pole)
        cur.append(add(i[p], times(alpha, b)))
    return cur, sub(d, mul(total(i[p] for p in zero), 1, 44))


one = (Q(1), Q(1))


def proof(x, ratios, radius=0):
    i, d, s = signal(0), (0, 0), 13
    xx = span(x - radius, x + radius)
    seq = []
    word = []
    for k, lr in enumerate(ratios):
        i1, d1 = stepI(i, d, k, s, one)
        r = signal(k + 2)
        goods = []
        definite = []
        for m, t in adj[s]:
            i2, d2 = stepI(i1, d1, k + 1, t, one)
            I = total(sq(sub(a, b)) for a, b in zip(i2, r))
            D = sq(d2)
            if I[0] > 225 * H or D[0] > 64 * H:
                continue
            goods.append((m, t, mul(add(I, mul(D, 3)), 1, 10000)))
            if I[1] <= 225 * H and D[1] <= 64 * H:
                definite.append(goods[-1])
        if not definite:
            return None
        low = min(f[0] for _, _, f in goods) + xx[0]
        high = min(f[1] for _, _, f in definite) + xx[1]
        sure = [v for v in definite if v[2][1] <= low]
        if not sure:
            return None
        m, t, f = min(sure, key=lambda v: (v[0], v[2][1], v[1]))
        for j, u, g in goods:
            if u == t or g[0] > high:
                continue
            if j < m or (j == m and g[0] <= f[1]):
                return None
        i, d = stepI(i, d, k, s, lr)
        s = t
        word.append(t)
        seq.append(m)
    return tuple(word), tuple(seq)


def fixed_cover(a, b, n=5, depth=0):
    w = proof(X, [(a, b)] * n)
    if w is not None:
        yield a, b, sum(w[1])
        return
    if depth >= 16:
        raise ValueError((a, b))
    c = (a + b) / 2
    yield from fixed_cover(a, c, n, depth + 1)
    yield from fixed_cover(c, b, n, depth + 1)


def run():
    def test(x, ls):
        ans = proof(x, [(q, q) for q in ls])
        assert ans == route(x, ls)[:2] and ans is not None, (x, ls, ans)
        return ans[1]

    for j in (1, 2, 3):
        m = test(Q(j, 1000), [Q(1)] * 11)
        rad = Q(1, 100000)
        assert proof(Q(j, 1000), [(1 - rad, 1 + rad)] * 11, rad)[1] == m
        print("E01", j, "/1000", m, sum(m), "certified x and L/L0 radius", rad)
        assert sum(m) == [7, 8, 6][j - 1]
    a, b = Q(7, 10), Q(13, 10)
    for l in (a, Q(17, 20), Q(1)):
        m = test(X, [l] * 15)
        assert proof(X, [(max(a, l - rad), l + rad)] * 15, rad)[1] == m
        print("E06", l, "k=14 m=", m[14])
        assert m[14] == {a: 1, Q(17, 20): 0, Q(1): 2}[l]
    res = [(sum(test(X, ls)), ls) for ls in product((a, b), repeat=5)]
    print("E04 max over two-point product", max(res))
    print("E04 endpoints fixed", sum(test(X, [a] * 5)), sum(test(X, [b] * 5)))
    cover = list(fixed_cover(a, b))
    print("E04 fixed cover", cover)
    print(
        "E04 continuous fixed domain covered by",
        len(cover),
        "closed intervals. Totals",
        {c for _, _, c in cover},
    )
    assert {c for _, _, c in cover} == {2} and max(res)[0] == 3


if __name__ == "__main__":
    run()
