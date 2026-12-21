"""Recheck the full-window counterexample and test the combinatorial bound."""

from fractions import Fraction as Q
from itertools import groupby, product
from math import comb

from npc2_certify import one, proof, run
from npc2_check import S
from npc2_gap import main as gap_audit
from npc2_runs import test


def components(bits):
    return sum(v for v, g in groupby(bits))


def R(n, b):
    # [t^b] (1-t^3)(1-t^4)^(n-1)/(1-t)^n
    def coeff(d):
        return sum(
            (-1) ** j * comb(n - 1, j) * comb(n - 1 + d - 4 * j, n - 1)
            for j in range(min(n - 1, d // 4) + 1)
        )

    return coeff(b) - coeff(b - 3)


def discrete_check():
    cases = 0
    for n in range(1, 9):
        sums = [sum(w) for w in product(range(3, -1, -1), repeat=n)]
        for b in range(3 * n):
            expected = R(n, b)
            observed = components(t <= b for t in sums)
            assert expected == observed, (n, b, expected, observed)
            cases += 1
    print("Full lexicographic words: exact agreement in", cases, "(N,B) cases")
    print("Abstract R(11,7)=", R(11, 7))
    print("Digits of R(2000,1777)=", len(str(R(2000, 1777))))


def window():
    rows = []
    rad = Q(1, 10**10)
    for j, a in enumerate(
        (2166, 2196, 2204, 2212, 2214, 2222, 2230, 2258, 2264, 2268, 2276, 2318, 2322)
    ):
        w = proof(Q(a, 10**6), [one] * 2000, rad)
        assert w is not None
        word, m = w
        dec = sum(m)
        gates = {-1: (0, 0, 1, 1), 0: (0, 1, 1, 0), 1: (1, 1, 0, 0)}
        gate = 0
        last = 13
        for t in word[:-1]:
            gate += sum(
                u < v for a, b in zip(S[last], S[t]) for u, v in zip(gates[a], gates[b])
            )
            last = t
        assert gate == sum(m[:-1])
        assert len(m) == 2000 and (dec <= 1777) == (gate <= 1777) == (j % 2 == 0)
        rows.append((a, dec, gate))
        print("x_center*10^6,decision,gate", a, dec, gate, flush=True)
    assert components(d <= 1777 for x, d, g in rows) == 7
    print("At least seven components in each of the two feasible sets, radius", rad)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Do not use -O")
    run()
    test()
    discrete_check()
    gap_audit()
    window()
