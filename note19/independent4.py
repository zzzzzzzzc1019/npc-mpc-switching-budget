"""Independent exact checks of Theorem 4. No data files, imports from this project or sampling."""
from fractions import Fraction as Q
from itertools import combinations, product
from collections import Counter
import json


def local(h, s, j, ordered, n, slope):
    # Lexicographic cuts make [lo,hi) include theta=1 iff hi=(1,1).
    # A singleton at that endpoint would survive as [(1,0),(1,1)).
    alpha = Q(j - 1, s)
    initial = alpha if ordered else (Q(1), Q(1), alpha / n)
    leaves = [((0, 0), (1, 1), initial, 0)]
    for k in range(1, h + 1):
        children = []
        for lo, hi, x, word in leaves:
            if ordered:
                m = int(x)
                assert 0 <= m < k
                rank = m * (2*h - m + 1) // 2 + h - k + 1
                cut = (1 - (rank + x - m) / n) / slope
                states = (x, x + 1)
            else:
                a, z, y = x
                states = [(a/2, z/4, y/2 + u*z/4) for u in (0, 1)]
                base = [(yy - aa + zz/2)**2 for aa, zz, yy in states]
                gain = [slope * (a + (2*u-1)*z)**2 / 16 for u in (0, 1)]
                assert gain[1] > gain[0]
                cut = (base[0] - base[1]) / (gain[1] - gain[0])
            # Action one requires strictly lower cost. Equal scores select zero.
            for u, l, r in [(1, lo, min(hi, (cut, 0))), (0, max(lo, (cut, 0)), hi)]:
                if l < r:
                    children.append((l, r, states[u], 2*word + u))
        leaves = children
    assert len(leaves) == len({row[3] for row in leaves}) == n
    previous = (0, 0)
    for lo, hi, x, word in leaves:
        assert lo == previous and lo[0] < hi[0]
        previous = hi
        residual = x - h - 1 if ordered else (x[2] - x[0]) / x[1]
        yield lo[0], hi[0], residual
    assert previous == (1, 1)


def constructions(h, s, ordered, stats):
    n = 1 + h*(h+1)//2 if ordered else 2**h
    length = 1 + s*(n-1)
    ends = {0, 1}
    bad = [[] for _ in range(s)]
    for j in range(1, s+1):
        for l, r, residual in local(h, s, j, ordered, n, Q(length, s*n)):
            stats['local_cells'] += 1
            ends.add(r)
            for d in range(1, s+1):
                margin = residual + Q(2*d+1, 2*s)
                assert abs(margin) >= Q(1, 2*s)
                if margin > 0:
                    assert l == 0
                    bad[d-1].append((j, r))
    cuts = sorted(ends)
    assert cuts == [Q(i, length) for i in range(length+1)]
    stats['joint_cells'] += length
    stats['partitions'] += 1
    for d, failures in enumerate(bad, 1):
        assert [j for j, r in failures] == list(range(s-d+1, s+1))
        first = max(r for j, r in failures)
        rp = (1 - first) / 2
        rc = max(r-l for l, r in zip(cuts, cuts[1:]) if l >= first) / 2
        assert rp == Q(length-d, 2*length) and rc == Q(1, 2*length)
        assert rp / rc == length - d
        stats['terminal_variants'] += 1


def exhaustive(s, n, stats):
    # All interval partitions of four points and three open gaps, with arbitrary
    # pass/fail labels. This superset need not be implementable by a controller.
    widths = (0, 1, 0, 2, 0, 4, 0)
    profiles = []
    for count in range(1, n+1):
        for cuts in combinations(range(1, len(widths)), count-1):
            for signs in product((-1, 1), repeat=count):
                if max(signs) < 0:
                    continue
                ids = [sum(c <= i for c in cuts) for i in range(len(widths))]
                profiles.append(tuple(signs[p]*(p+1) for p in ids))
    for rows in product(profiles, repeat=s):
        d = sum(min(row) < 0 for row in rows)
        words = list(zip(*rows))
        ok = [min(w) > 0 for w in words]
        if not d or not any(ok[1::2]):
            continue
        good = {w for w, passed in zip(words, ok) if passed}
        refined = 1 + sum(len(set(col))-1 for col in zip(*good))
        assert len(good) <= refined <= 1+s*(n-1)-d
        peak_p = peak_c = p = c = 0
        for i, width in enumerate(widths):
            p = p+width if ok[i] else 0
            c = (c if i and words[i] == words[i-1] else 0) + width if ok[i] else 0
            peak_p, peak_c = max(peak_p, p), max(peak_c, c)
        assert 0 < peak_c <= peak_p <= len(good)*peak_c
        seq=list(dict.fromkeys(w for w,p in zip(words,ok) if p))
        projected=[len(set(col)) for col in zip(*seq)]
        missing=sum(n-int(min(row)<0)-m for row,m in zip(rows,projected))
        multi=sum(sum(x!=y for x,y in zip(u,v))-1 for u,v in zip(seq,seq[1:]))
        # Use an actual longest connected interval, keeping point failures.
        parts=[[]]
        for i,passed in enumerate(ok):
            if passed:parts[-1].append(i)
            else:parts.append([])
        U=max(parts,key=lambda xx:sum(widths[i] for i in xx))
        lengths=[sum(widths[i] for i in U if words[i]==w) for w in seq]
        assert 0<=missing and 0<=multi and max(lengths)<=peak_c
        A=1+s*(n-1)-d
        assert A*peak_c-peak_p==(missing+multi)*peak_c+sum(peak_c-z for z in lengths)
        eq=missing==multi==0 and min(lengths)==peak_c
        assert eq==(peak_p==A*peak_c)
        if A*peak_c-peak_p<peak_c:
            assert missing==multi==0 and min(lengths)>0
            assert len([part for part in parts if part])==1
            for row in rows:
                assert len(set(row))==n
                if min(row)<0:
                    assert len({w for w in row if w<0})==1 and (row[0]<0 or row[-1]<0)
            deficit=A*peak_c-peak_p
            for k in range(1,A):
                assert abs(A*sum(lengths[:k])-k*peak_p)<=deficit*max(k,A-k)
            stats['gap_below_one']+=1
        stats['equality']+=int(eq)
        stats['eligible_profiles'] += 1
        stats['isolated_failure_profiles'] += any(
            ok[i-1] and not ok[i] and ok[i+1] for i in (2, 4))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    results = {}
    for ordered, last in [(False, 10), (True, 16)]:
        stats = Counter()
        for h, s in product(range(1, last+1), (1, 2, 4, 7)):
            constructions(h, s, ordered, stats)
        results['ordered' if ordered else 'general'] = stats
    for s, n in [(3, 2), (2, 4)]:
        stats = Counter()
        exhaustive(s, n, stats)
        results[f'upper_S{s}_n{n}'] = stats
    print(json.dumps(results, indent=2))
