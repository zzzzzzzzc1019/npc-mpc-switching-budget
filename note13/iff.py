"""A local necessary and sufficient test for the two hard constraints.

Run python -B iff.py. Uses tube.py and the Note 6 seed. No simulation files.
For every fixed ell in the certified inner interval, and every integer word
q[30:4000] over 7048..7060, success is equivalent to q[844] == 7060.
Success means all 2001 sliding counts <= 1777 and peak |d| <= 8 V.
This is a finite restart at v=0.90, with the first 30 counts already given.
The RMSE is not a constraint. No claim is made about other parameter sets.
"""
from itertools import combinations
from math import prod

from tube import F, Q, bracket, ceil, forced

if not __debug__:
    raise RuntimeError("Keep assertions enabled.")

FIRST, LAST = 30, 3999
LOW, HIGH = 7048, 7060
SIZE = HIGH - LOW + 1
N = LAST - FIRST + 1
PIVOT = 844

# Internal node (k, split, left, right): q[k] < split or q[k] >= split.
# Leaf (ok, value): exact maximum count if ok, first breach index otherwise.
FAIL = (1869, 7052, (False, 1993), (False, 1995))
A = (3915, 7054, (True, 1767), (True, 1767))
B = (3467, 7055, (True, 1773), (True, 1770))
C = (3839, 7059, (True, 1768), (True, 1768))
D = (3397, 7059, (True, 1768), C)
PASS = (2180, 7051, (True, 1770), (3126, 7055, A, (3240, 7049, B, D)))
TREE = (PIVOT, 7060, FAIL, PASS)


def partition(node, ranges):
    """Disjoint and exhaustive by integer bisection of a fresh coordinate."""
    if len(node) == 2:
        ok, value = node
        assert isinstance(ok, bool)
        yield ranges, ok, value
        return
    k, split, left, right = node
    assert max(ranges, default=FIRST - 1) < k <= LAST
    assert LOW < split <= HIGH
    yield from partition(left, {**ranges, k: (LOW, split - 1)})
    yield from partition(right, {**ranges, k: (split, HIGH)})


def check_leaf(ranges, ok, expected):
    # Every coordinate absent from ranges may vary arbitrarily, including
    # before and after the pivot. The price affects only the current score.
    assert ranges[PIVOT] == ((HIGH, HIGH) if ok else (LOW, HIGH - 1))
    guards, end, count, history = forced(
        90, LOW, 12978, stop=LAST if ok else None,
        limits=lambda k: ranges.get(k, (LOW, HIGH)), require_pass=ok)
    assert max(ranges) <= end and len(history) == end + 1
    cmds = {k: t for *_, k, t, j in guards if t >= 0}
    assert set(cmds) == set(range(FIRST, end + 1))
    if ok:
        assert end == LAST
        prefix = [0]
        for m in history:
            prefix.append(prefix[-1] + m)
        observed = max(prefix[i + 2000] - prefix[i] for i in range(2001))
        assert observed == expected <= 1777
        # tube.py enforces the historical peak and first latched step,
        # then supplies one lower and one upper voltage guard per decision.
        assert sum(t < 0 for *_, t, j in guards) == 2 * N
    else:
        assert end == expected < 2000
        assert sum(history[:-1]) <= 1777 < sum(history) == count == 1778
        observed = count
    a, b = (bracket(guards, side)[0] for side in (1, -1))
    print('ranges', ranges, 'ok', ok, 'end', end,
          'maxM' if ok else 'count_so_far', observed, 'ticks', a, b, flush=True)
    return a, b, cmds


def audit():
    traces = []
    words = {True: 0, False: 0}
    pos, neg = [], []
    for ranges, ok, expected in partition(TREE, {}):
        a, b, cmds = check_leaf(ranges, ok, expected)
        pos.append(a)
        neg.append(b)
        traces.append((ranges, cmds))
        words[ok] += prod(h - l + 1 for l, h in ranges.values()) * SIZE**(N - len(ranges))
    assert len(traces) == 10 and len(pos) == len(neg)
    assert sum(words.values()) == SIZE**N
    assert words[True] == SIZE**(N - 1)
    # Each split corresponds to the first actual command difference.
    for (l, u), (r, v) in combinations(traces, 2):
        pivot = min(k for k in l.keys() & r.keys() if l[k] != r[k])
        assert all(u[k] == v[k] for k in range(FIRST, pivot))
        assert u[pivot] != v[pivot]
    ell0 = F(12978, 10000)
    lo = ell0 * Q / (Q + min(pos))
    hi = ell0 * Q / (Q - min(neg))
    assert lo < ell0 < hi
    scale = 10**14
    rounded = (ceil(lo.numerator * scale, lo.denominator),
               hi.numerator * scale // hi.denominator)
    assert rounded == (129779992943820, 129780018614889)
    print('inner ell interval', lo, hi)
    print('inward endpoints times 10^14', *rounded)
    print('successful words: 13^3969 of 13^3970; no probability model assumed')


if __name__ == '__main__':
    audit()
