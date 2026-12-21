"""Bound the five-step count over an entire continuous product."""

from npc2_certify import (
    H,
    Q,
    X,
    add,
    adj,
    fixed_cover,
    mul,
    one,
    proof,
    signal,
    span,
    sq,
    stepI,
    sub,
    total,
)


def options(i, d, s, k):
    u, v = stepI(i, d, k, s, one)
    g = []
    D = []
    r = signal(k + 2)
    for m, t in adj[s]:
        y, z = stepI(u, v, k + 1, t, one)
        I = total(sq(sub(a, b)) for a, b in zip(y, r))
        A = sq(z)
        if I[0] > 225 * H or A[0] > 64 * H:
            continue
        item = (m, t, mul(add(I, mul(A, 3)), 1, 10000))
        g.append(item)
        if I[1] <= 225 * H and A[1] <= 64 * H:
            D.append(item)
    if not D:
        return None
    l, h = span(X, X)
    low = min(f[0] for _, _, f in g) + l
    high = min(f[1] for _, _, f in D) + h
    forced = [v for v in D if v[2][1] <= low]
    return [
        (m, t)
        for m, t, f in g
        if f[0] <= high
        and not any(j < m or (j == m and e[1] < f[0]) for j, _, e in forced)
    ]


def closed(box):
    states = [(signal(0), (0, 0), 13, 0)]
    for k in range(5):
        out = []
        for i, d, s, c in states:
            choices = options(i, d, s, k)
            if not choices or any(c + m > 3 for m, t in choices):
                return False
            if k == 4:
                continue
            y, z = stepI(i, d, k, s, box[k])
            out.extend((y, z, t, c + m) for m, t in choices)
        states = out
    return True


def cover(box, depth=0):
    if closed(box):
        return 1, depth
    if depth >= 20:
        raise ValueError(box)
    j = depth % 4
    a, b = box[j]
    c = (a + b) / 2
    u, k = cover(box[:j] + [(a, c)] + box[j + 1 :], depth + 1)
    v, l = cover(box[:j] + [(c, b)] + box[j + 1 :], depth + 1)
    return u + v, max(k, l)


def main():
    a, b = Q(7, 10), Q(13, 10)
    res = list(fixed_cover(a, b))
    assert {c for _, _, c in res} == {2}
    print("fixed cover", res, flush=True)
    print("full product upper 3, boxes and max depth", cover([(a, b)] * 4), flush=True)
    witness = (b, b, a, a, b)
    w = proof(X, [(l, l) for l in witness])
    assert w and sum(w[1]) == 3
    print("lower 3", w)


if __name__ == "__main__":
    main()
