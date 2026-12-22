"""Finite tests only. NumPy (binary64). Not an interval proof or an SST simulation."""

from itertools import product
import numpy as np


def screen():
    cases = (
        [("T1", 1.0, 0.0, 18000.0)]
        + [("T2", j / 100, 0.0, 18000.0) for j in range(70, 131)]
        + [("gap", (j+.5)/100, 0.0, 18000.0) for j in range(70,131-1)]
        + [(x, 1.0, 0.0, 18000.0) for x in ("T3_step", "T3_ramp", "T3_small")]
        + [
            ("T4_lead", 1.0, np.arccos(0.8), 18000.0),
            ("T4_lag", 1.0, -np.arccos(0.8), 18000.0),
            ("T5", 1.0, 0.0, np.sqrt(3) * 8164.97 / 0.94),
        ]
    )
    rows = [(eps,) + c for eps in (0.00202, 0.003, 50331/2**24) for c in cases]
    eps, tag, L, angle, V = map(np.array, zip(*rows))
    n = len(rows)
    ix = np.arange(n)
    S = np.array(list(product([-1, 0, 1], repeat=3)))
    D = abs(S[:, None, :] - S[None, :, :])
    allow = D.max(2) <= 1
    move = D.sum(2)
    v0 = (S - S.mean(axis=1, keepdims=True)) / 2
    v1 = (abs(S) - abs(S).mean(axis=1, keepdims=True)) / 2
    zero = (S == 0).astype(float)
    dc = V[:, None, None] * v0
    phase = np.arange(2002)[:, None] * np.pi / 1000 + [0, -2 * np.pi / 3, 2 * np.pi / 3]
    ref = 2000000 / 24494.91 * np.sin(phase[:, None, :] + angle[None, :, None])
    grid = 8164.97 * np.sin(phase)
    amp = np.ones((2000, n))
    for j, z in enumerate(tag):
        if z.startswith("T3"):
            amp[:1000, j] = 0.5
            if z == "T3_ramp":
                amp[1000:1100, j] = np.linspace(0.5, 1, 101)[1:]
            if z == "T3_small":
                amp[1000:, j] = 0.5 + np.minimum(100, np.arange(1, 1001) // 10) * 0.001
    i = ref[0] * amp[0, :, None]
    d = np.zeros(n)
    s = np.full(n, 13, int)
    counts = np.zeros(n, int)
    empty = counts.copy()
    peak = d.copy()
    for k in range(2000):
        b = (grid[k] - 0.1 * i - dc[ix, s] - d[:, None] * v1[s]) / 1378
        d1 = d - (i * zero[s]).sum(1) / 44
        i1 = i + b
        ip = (
            i1[:, None, :]
            + ((grid[k + 1] - 0.1 * i1)[:, None, :] - dc - d1[:, None, None] * v1)
            / 1378
        )
        vp = d1[:, None] - i1 @ zero.T / 44
        I = ((ip - amp[k, :, None, None] * ref[k + 2, :, :][:, None, :]) ** 2).sum(2)
        F = (I + 3 * vp**2) / 1e4
        G = np.where(allow[s] & (I <= 225) & (abs(vp) <= 8), F, np.inf)
        ok = G <= G.min(1)[:, None] + eps[:, None]
        best = np.where(ok, move[s], 9).min(1)
        fall = ~np.isfinite(G.min(1))
        empty += fall
        score = np.where(
            fall[:, None],
            np.where(allow[s], F + 0.001 * move[s] / 6, np.inf),
            np.where(move[s] == best[:, None], G, np.inf),
        )
        t = score.argmin(1)
        assert allow[s, t].all()
        counts += move[s, t]
        i = i + b / L[:, None]
        d = d1
        s = t
        peak = np.maximum(peak, abs(d))
    import csv
    from pathlib import Path
    with Path(__file__).with_name('screen.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['eps','test','ell','angle','V','M','empty','peak'])
        out.writerows(zip(eps,tag,L,angle,V,counts,empty,peak))
    assert np.array_equal(counts[(eps==0.003)&(tag=="T2")],counts[(eps==50331/2**24)&(tag=="T2")])
    for x in (0.00202, 0.003, 50331/2**24):
        for z in dict.fromkeys(tag):
            sel = (eps == x) & (tag == z)
            v = counts[sel]
            print(
                x,
                z,
                "cases, min, max, >1777, max fallbacks, peak |dv|:",
                sel.sum(),
                v.min(),
                v.max(),
                (v > 1777).sum(),
                empty[sel].max(),
                round(float(peak[sel].max()), 4),
            )
    assert list(counts[(eps == 0.003) & (tag == "T2")][[0, 30, 60]]) == [
        1545,
        1540,
        1562,
    ]
    assert counts[(eps == 0.00202) & (tag == "T1")][0] == 1838


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    screen()
