"""v0.2.0 model. No tuning is performed in the tested window."""

from npc2_certify import (
    H,
    Q,
    add,
    adj,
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


def options(i, d, s, k, x):
    u, v = stepI(i, d, k, s, one)
    poss = []
    sure = []
    for m, t in adj[s]:
        y, z = stepI(u, v, k + 1, t, one)
        I = total(sq(sub(a, b)) for a, b in zip(y, signal(k + 2)))
        A = sq(z)
        if I[0] > 225 * H or A[0] > 64 * H:
            continue
        item = (m, t, mul(add(I, mul(A, 3)), 1, 10000))
        poss.append(item)
        if I[1] <= 225 * H and A[1] <= 64 * H:
            sure.append(item)
    if not sure:
        return None
    low = min(f[0] for _, _, f in poss) + x[0]
    high = min(f[1] for _, _, f in sure) + x[1]
    forced = [row for row in sure if row[2][1] <= low]
    return [
        (m, t)
        for m, t, f in poss
        if f[0] <= high
        and not any(j < m or (j == m and g[1] < f[0]) for j, _, g in forced)
    ]


def upper(box, x, N=11, B=7):
    states = [(signal(0), (0, 0), 13, 0)]
    for k in range(N):
        out = []
        for i, d, s, c in states:
            acts = options(i, d, s, k, x)
            if not acts or any(c + m > B for m, t in acts):
                return None
            y, z = stepI(i, d, k, s, box)
            out.extend((y, z, t, c + m) for m, t in acts)
        states = out
        if len(states) > 256:
            return None
    return max(u[-1] for u in states)


def cover(a, b, x, B, depth=0):
    value = upper((a, b), x, 11, B)
    if value is not None:
        yield a, b, value, depth
        return
    if depth >= 15:
        raise ValueError(("Unresolved", a, b, x))
    c = (a + b) / 2
    yield from cover(a, c, x, B, depth + 1)
    yield from cover(c, b, x, B, depth + 1)


def short():
    # Prove the upper bound on every closed box, then match by a fixed
    # nominal lower witness that works for the entire tolerance interval.
    a, b = Q(7, 10), Q(13, 10)
    r = Q(1, 10**5)
    for j, B in [(1, 7), (2, 8), (4, 5)]:
        mid = Q(j, 1000)
        rows = list(cover(a, b, span(mid - r, mid + r), B))
        assert rows[0][0] == a and rows[-1][1] == b
        assert all(u[1] == v[0] for u, v in zip(rows, rows[1:]))
        assert all(t[0] < t[1] and t[2] <= B for t in rows)
        witness = proof(mid, [one] * 11, r)
        assert witness and sum(witness[1]) == B
        print(
            "x/0.001, worst, boxes, depth, nominal word:",
            j,
            B,
            len(rows),
            max(t[3] for t in rows),
            "".join(map(str, witness[1])),
            flush=True,
        )


def long():
    # Verify all 16 cases from the model, with no external results CSV.
    from npc2_check import S

    gates = {-1: (0, 0, 1, 1), 0: (0, 1, 1, 0), 1: (1, 1, 0, 0)}
    r = Q(1, 10**10)
    for x, l in [(2286, 128), (2294, 116), (2310, 126), (2322, 124)]:
        counts = []
        for v in [70, 100, 130, l]:
            a = Q(v, 100)
            rho = Q(1, 10**11) if v == l else Q(0)
            result = proof(Q(x, 10**6), [(a - rho, a + rho)] * 2000, r)
            assert result is not None
            word, m = result
            last = 13
            gate = 0
            assert len(m) == len(word) == 2000
            for k, t in enumerate(word):
                edge = sum(
                    i < j
                    for c, d in zip(S[last], S[t])
                    for i, j in zip(gates[c], gates[d])
                )
                assert edge == m[k] and (m[k], t) in adj[last]
                if k < 1999:
                    gate += edge
                last = t
            assert gate == sum(m[:-1])
            counts.append((sum(m), gate))
        assert all(max(c) <= 1777 for c in counts[:3]) and min(counts[3]) > 1777
        print(
            "micro-x, interior L percent, pairs (70,100,130,interior):",
            x,
            l,
            counts,
            flush=True,
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    short()
    long()
