"""Reproduce and check six one-sided boundaries of forced NPC prefixes.

Run python -B endpoints.py with Python 3.10+ and the public Note 6 seed.
The broad bracket and uniqueness proof use tube.py. The final point checks
share the Note 6 outward arithmetic but do not use the Taylor score bounds.
Each reported pair (lo, hi) strictly encloses 10**22 * abs(theta_root).
The endpoint label describes the prefix under smallest-action-index ties.
It does not locate the boundary of the entire infeasible set.
"""
from tube import Q, bracket, boundary, forced
from verify import F, add, diff, enclose, opts, read, rotate, scale, step, times, total

if not __debug__:
    raise RuntimeError("Keep assertions enabled.")

GRID = 10**22
CASES = (
    (90, 7054, 12978, 7054, None, False),
    (90, 7052, 12978, 7059, None, False),
    (90, 7054, 7318, 7054, 2921, True),
)


def score(px, pd, action, ne, ref, voltage, n):
    i, d = step(px, pd, action, ne, voltage)
    err = [diff(x, y) for x, y in zip(i, ref)]
    return add(total(times(x, x) for x in err), scale(times(d, d), n, 100))


def point(case, acts, active, theta, check=None):
    """Evaluate the active margin or recheck a rational point from scratch.

    With check='in', verify every competitor at its own worst price on
    every step. With check='out', verify the same comparisons up to the
    first divergence, then require the specified rival to win strictly
    at the price that minimizes its margin against the original command.
    """
    n, qlo, e4, qhi, stop, voltage_guard = case
    pivot, winner, rival = active
    gain = enclose(F(10000, e4) * (1 + theta))
    i, d, latched, e, r, voltage, history, _ = read()
    last = max(acts) if check == 'in' else pivot
    for k in range(30, last + 1):
        ne = rotate(e)
        r = rotate(r)
        t = acts[k]
        if check or k == pivot:
            px, pd = step(i, d, latched, e, voltage)
            ref = rotate(r)
            costs = dict(opts[latched])
            choices = costs if check else (winner, rival)
            base = {j: score(px, pd, j, ne, ref, voltage, n) for j in choices}

            def margin(j, a, q):
                return add(diff(base[j], base[a]), enclose(F((costs[j] - costs[a]) * q, 600)))

            def worst(j):
                return qhi if costs[j] < costs[t] else qlo

            if k == pivot:
                assert t == winner
                price = worst(rival)
                gap = margin(rival, t, price)
                if check is None:
                    return gap
                if check == 'out':
                    assert gap[1] < 0
                    assert all(margin(j, rival, price)[0] > 0 for j in costs if j != rival)
                    return price
            assert all(margin(j, t, worst(j))[0] > 0 for j in costs if j != t)
            history.append(costs[t])
        i, d = step(i, d, latched, e, voltage, gain)
        latched, e = t, ne
    assert check == 'in' and len(history) == last + 1
    if voltage_guard:
        assert stop == last
        low, high = step(i, d, latched, e, voltage, gain)[1]
        limit = enclose(F(8))[1]
        assert low > limit or high < -limit
    else:
        assert sum(history[-2000:]) > 1777


def refine(case, guards, acts, side):
    inner, _, outer, active = bracket(guards, side)
    mark = boundary(guards, side, outer)
    assert mark and mark[:3] == active and active[1] >= 0
    [row] = [z for z in guards if z[-3:] == active]
    _, _, sl, sr, c, k, t, j = row
    b, B = (sl, sr) if side > 0 else (-sr, -sl)
    # g(x) is the rival-minus-winner margin in Note 6 integer units,
    # x = abs(theta). On the whole broad bracket: 0 < m <= -g'(x) <= M.
    m = F(-B * Q - 5 * c * outer, Q)
    M = F(-b * Q + 5 * c * outer, Q)
    assert 0 < m <= M
    left, right = F(inner, Q), F(outer, Q)
    for _ in range(24):
        if (right - left) * GRID * 1000 <= 1:
            break
        x = (left + right) / 2
        bounds = point(case, acts, active, side * x)
        corrections = [v / slope for v in bounds for slope in (m, M)]
        left = max(left, x + min(corrections))
        right = min(right, x + max(corrections))
        assert left <= right
    lo = (left * GRID) // 1
    hi = -((-right * GRID) // 1)
    assert hi == lo + 1
    assert F(inner, Q) <= F(lo, GRID) < F(hi, GRID) <= F(outer, Q)
    point(case, acts, active, F(side * lo, GRID), 'in')
    price = point(case, acts, active, F(side * hi, GRID), 'out')
    print('side', side, 'lo', lo, 'hi', hi, 'q', price, 'k', k,
          'winner', t, 'rival', j, 'prefix endpoint', mark[3])
    return lo, hi


def audit(case):
    guards, end, _, _ = forced(*case)
    acts = {k: t for *_, k, t, j in guards if t >= 0}
    assert set(acts) == set(range(30, end + 1))
    assert all(t < 0 or acts[k] == t for *_, k, t, j in guards)
    print('case', case, 'last decision', end)
    pos, neg = (refine(case, guards, acts, side) for side in (1, -1))
    # Positive theta decreases the physical inductance.
    ell0 = F(case[2], 10000)
    left = ell0 / (1 + F(pos[0], GRID))
    right = ell0 / (1 - F(neg[0], GRID))
    print('certified inner ell interval', left, right)
    if case[1:4] == (7052, 12978, 7059):
        for code, guard in ((7051, (1869, 1, 2)), (7060, (844, 24, 25))):
            fixed = (90, code, 12978, code, None, False)
            assert point(fixed, acts, guard, F(0), 'out') == code
            print('different decision at central inductance', code, guard)


if __name__ == '__main__':
    for case in CASES:
        audit(case)
