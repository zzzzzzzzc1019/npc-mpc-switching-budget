"""Reproduce the two numerical examples with NumPy and Python 3.12.
Usage: python simulate.py output-directory
All cases run in parallel along the first array dimension. No future load
information and no simulated actual inductance enter the predictive policy.
"""

import csv
import sys
from itertools import product
from pathlib import Path

import numpy as np

T = 1e-5
L0 = 0.01378
R = 0.1
C = 440e-6
E = 8164.97
a0 = T / L0
tol = 0.002195439342265385
states = np.array(list(product([-1, 0, 1], repeat=3)))
ds = np.abs(states[:, None, :] - states[None, :, :])
legal = ds.max(2) <= 1
m = ds.sum(2)
v0 = (states - states.mean(1, keepdims=True)) / 2
v1 = (abs(states) - abs(states).mean(1, keepdims=True)) / 2
zero = (states == 0).astype(float)


def save(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def decide(i, d, s, grid_now, grid_next, ref_next, v0dc, ep):
    """State s is latched. Choose the command for the next interval."""
    ix = np.arange(len(s))
    z = legal[s]
    mov = m[s]
    b0 = grid_now - R * i - v0dc[ix, s] - d[:, None] * v1[s]
    d1 = d - T / C * (i * zero[s]).sum(1)
    b1 = grid_next - R * i
    u = b0 + b1
    cand = v0dc + d1[:, None, None] * v1
    x = np.full((len(i), 1), a0)
    tmp = i + x * (u - R * x * b0) - ref_next
    err = tmp[:, None, :] - x[:, :, None] * cand
    I = (err * err).sum(2)
    D = d1[:, None] - T / C * ((i + x * b0) @ zero.T)
    F = I / 1e4 + 3 * (D / 100) ** 2
    good = z & (I <= 225) & (D**2 <= 64)
    G = np.where(good, F, np.inf)
    best = G.min(1)
    empty = ~np.isfinite(best)
    use = good & (F <= best[:, None] + ep)
    least = np.where(use, mov, 9).min(1)
    epscost = np.where(use & (mov == least[:, None]), F, np.inf)
    backup = np.where(z, F + 0.001 * mov / 6, np.inf)
    win = np.where(empty[:, None], backup, epscost).argmin(1)
    assert z[ix, win].all() and np.array_equal(good[ix, win], ~empty)
    # Encode empty-set fallback as a single available action at regret zero.
    forced = np.where(np.arange(27) == win[:, None], 0, np.inf)
    cost = np.where(empty[:, None], forced, G - np.where(empty, 0, best)[:, None])
    return b0, d1, mov, win, cost, empty


def initialize(N, dc, angle, amplitude):
    n = len(dc)
    t = np.arange(N + 2) * T
    phase = (2 * np.pi * 50) * t[:, None] + np.array([0, -2 * np.pi / 3, 2 * np.pi / 3])
    grid = E * np.sin(phase[:, None, :] + np.zeros((n, 1)))
    ref = amplitude[:, :, None] * np.sin(phase[:, None, :] + angle[:, None])
    # Hold present amplitude, advance the known grid phase by two samples.
    ref2 = amplitude[:N, :, None] * np.sin(phase[2:, None, :] + angle[:, None])
    v0dc = dc[:, None, None] * v0
    return grid, ref2, v0dc, ref[0].copy(), np.zeros(n), np.full(n, 13, dtype=int)


def forks(out):
    """Thirty-one possible continuations per policy. Compare at k=22000."""
    N = 24000
    test = []
    method = []
    shifts = []
    modes = []
    for typ in ["hold", "step", "ramp", "stairs", "small", "down"]:
        for off in [0] if typ == "hold" else [1, 125, 625, 1125, 1625, 1875]:
            for name in ("Fixed", "Roll", "B"):
                test.append(typ + str(off))
                method.append(name)
                shifts.append(off)
                modes.append(typ)
    arm = np.array(method)
    n = len(arm)
    ix = np.arange(n)
    ep = np.full((n, 1), tol)
    rolling = np.isin(arm, ["Roll", "B"])
    stale = np.zeros(n, bool)
    amp = 1e6 * 2 / (3 * E)
    amp_now = np.full((N + 2, n), amp)
    for h in ix:
        # Full load until k=10000, half thereafter
        amp_now[10000:, h] = amp * 0.5
        rise = 22000 + shifts[h]
        mode = modes[h]
        if mode == "hold":
            continue
        target = {"small": 0.6, "down": 0.4}.get(mode, 1.0)
        amp_now[rise:, h] = amp * target
        if mode in ["ramp", "stairs"]:
            seq = (
                amp * np.linspace(0.5, 1.0, 101)[1:]
                if mode == "ramp"
                else amp * np.repeat(np.linspace(0.5, 1.0, 11)[1:], 100)
            )
            nfill = min(len(seq), len(amp_now) - rise)
            amp_now[rise : rise + nfill, h] = seq[:nfill]

    grid, ref2, v0dc, i, d, s = initialize(N, np.full(n, 18e3), np.zeros(n), amp_now)
    J = np.zeros((N + 1, n, 7))  # currents, imbalance, state, empty, turn-ons
    last = states[s]  # No rising edges charged at initialization.
    threshold = np.full((2000, n, 3), np.inf)
    log = []
    budget = 1777
    block_eps = np.zeros((2000, n))
    prev = np.full(n, np.nan)
    oldcount = np.zeros(n, int)
    for k in range(N):
        if k == 22000:
            for name in ("Fixed", "Roll", "B"):
                idx = np.flatnonzero(arm == name)
                for h in idx:
                    assert np.array_equal(J[:k, h], J[:k, idx[0]])
                    assert np.array_equal(threshold[:, h], threshold[:, idx[0]])
                for v in [i, d, s, ep, stale, prev, oldcount, amp_now[k]]:
                    assert (v[idx] == v[idx[0]]).all()
            hist = threshold.copy()
            ini = ep[:, 0].copy()
        if k:
            jump = np.sqrt(1.5) * abs(amp_now[k] - amp_now[k - 1]) > 15.0
            ep[(arm == "B") & jump, 0] = tol
            if k % 2000:
                stale |= jump
        block_eps[k % 2000] = ep[:, 0]
        b0, d1, mov, win, cost, empty = decide(
            i, d, s, grid[k], grid[k + 1], ref2[k], v0dc, ep
        )
        for r in range(3):
            threshold[k % 2000, :, r] = np.where(mov <= r, cost, np.inf).min(1)
        if (k + 1) % 2000 == 0:
            stamp = k + 1
            raw = threshold.transpose(1, 0, 2).reshape(n, -1)
            star = np.partition(raw, raw.shape[1] - budget - 1, axis=1)[
                :, raw.shape[1] - budget - 1
            ]
            assert np.isfinite(star).all()
            win_on = J[stamp - 2000 : k, :, 6].sum(0) + mov[ix, win]
            mask = ~stale
            assert (win_on[mask] == (raw > ep).sum(1)[mask]).all()
            actual = np.sum(threshold > block_eps[:, :, None], axis=(0, 2))
            assert np.array_equal(actual, win_on)
            # 12 simulated ideal device rising edges in same nominal time block (no initial switching)
            q = states[J[stamp - 2000 : k, :, 4].astype(int)]
            q = np.concatenate((q, states[s][None, :, :]), axis=0)
            qq = np.concatenate((last[None, :, :], q), axis=0)
            last = q[-1]
            edges = np.stack((qq == 1, qq >= 0, qq <= 0, qq == -1), axis=3)
            gate = np.sum(~edges[:-1] & edges[1:], axis=(0, 2, 3))
            assert np.array_equal(
                gate,
                win_on - mov[ix, win] + (J[stamp - 2001, :, 6] if k >= 2000 else 0),
            )
            invcount = np.sum(raw > star[:, None], axis=1)
            assert np.all(invcount <= budget)
            transferred = np.all(block_eps == prev, axis=0) & rolling
            for h in ix:
                tr = bool(transferred[h])
                log.append(
                    {
                        "test": test[h],
                        "method": arm[h],
                        "cycle": stamp // 2000,
                        "eps_at_end": ep[h, 0],
                        "actual": int(win_on[h]),
                        "budget": budget,
                        "delta": int(win_on[h] - budget),
                        "inverse": star[h],
                        "frozen_on": invcount[h],
                        "gate_on": int(gate[h]),
                        "gate_delta": int(gate[h] - budget),
                        "unchanged_inverse": int(tr),
                        "prev_frozen": int(oldcount[h]) if tr else "",
                        "drift_count": int(actual[h] - oldcount[h]) if tr else "",
                        "drift_cdf": (actual[h] - oldcount[h]) / 6000 if tr else "",
                        "resets": int(
                            np.sum(
                                np.sqrt(1.5)
                                * np.abs(
                                    np.diff(amp_now[max(0, stamp - 2001) : stamp, h])
                                )
                                > 15
                            )
                        )
                        if arm[h] == "B"
                        else 0,
                    }
                )
            prev = star.copy()
            oldcount = invcount.copy()
            update = rolling & ~((arm == "B") & stale)
            ep[update, 0] = star[update]
            stale[:] = False
        J[k, :, :3] = i
        J[k, :, 3] = d
        J[k, :, 4] = s
        J[k, :, 5] = empty
        J[k, :, 6] = mov[ix, win]
        i = i + a0 * b0
        d = d1
        s = win
    rows = []
    prefix = []
    for h in ix:
        rec = log[-n + h]
        refh = hist[:, h, :]
        applied = block_eps[:, h, None]
        crosses = threshold[:, h, :] > applied
        refbit = refh > ini[h]
        up = int((crosses & ~refbit).sum())
        dn = int((~crosses & refbit).sum())
        old = int(refbit.sum())
        assert rec["actual"] == old + up - dn
        if arm[h] == "B" and rec["resets"] == 0:
            assert rec["unchanged_inverse"]
        resets = rec["resets"]
        seq = J[22000:, h, 6][:2000].astype(int)
        assert int(seq.sum()) == rec["actual"]
        carry = int(J[21999, h, 6])
        for left in [2000, 1000, 100, 40, 30, 20, 10, 1, 0]:
            t0 = 2000 - left
            c0 = int(seq[:t0].sum())
            # gate is carry plus first N-1 decisions, free suffix of max 3 each
            gatemin = carry + int(seq[: min(t0, 1999)].sum())
            gmax = gatemin + 3 * max(left - 1, 0)
            assert (
                c0 <= rec["actual"] <= c0 + 3 * left
                and gatemin <= rec["gate_on"] <= gmax
            )
            prefix.append(
                {
                    "future": modes[h],
                    "offset": shifts[h],
                    "policy": arm[h],
                    "fixed_steps": t0,
                    "unconstrained_steps": left,
                    "carry": carry,
                    "decision_min": c0,
                    "decision_max": c0 + 3 * left,
                    "gate_min": gatemin,
                    "gate_max": gmax,
                    "both_upper_ok": int(max(c0 + 3 * left, gmax) <= budget),
                }
            )
        pos = np.where(np.cumsum(seq) > budget)[0]
        rows.append(
            {
                "future": modes[h],
                "offset": shifts[h],
                "policy": method[h],
                "x": ini[h],
                "historical": old,
                "slack": budget - old,
                "reset": resets,
                "constant": int(np.all(applied == ini[h])),
                "up": up,
                "down": dn,
                "decision": rec["actual"],
                "gate": rec["gate_on"],
                "excess": rec["delta"],
                "first_over_k": int(22000 + pos[0]) if pos.size else "",
                "empty": int(J[22000:24000, h, 5].sum()),
            }
        )
    save(out / "forks.csv", rows)
    save(out / "prefix.csv", prefix)
    print("Same-history comparisons verified", len(rows))


def separation(out):
    """Frozen cap versus constant switching price, and a separate feedback rerun."""
    N = 40000
    cases = ["T1", "T2_L70", "T2_L130", "T3", "T4_lead", "T4_lag", "T5"]
    c = np.repeat(np.arange(7), 2)
    p = np.tile([0, 1], 7)
    n = len(c)
    ix = np.arange(n)
    ep = np.where(p == 0, tol, 0.0022128813822300283)[:, None]
    L = np.select([c == 1, c == 2], [0.7 * L0, 1.3 * L0], L0)
    angle = np.select([c == 4, c == 5], [np.arccos(0.8), -np.arccos(0.8)], 0.0)
    dc = np.where(c == 6, np.sqrt(3) * E / 0.94, 18e3)
    amp = 1e6 * 2 / (3 * E)
    amp_now = np.full((N + 2, n), amp)
    amp_now[10000:20000, c == 3] *= 0.5
    grid, ref2, v0dc, i, d, s = initialize(N, dc, angle, amp_now)
    counts = np.zeros((N, n), int)
    audit = np.flatnonzero(p == 0)
    threshold = np.full((N, len(audit), 3), np.inf)
    FM = np.full((N, len(audit), 4), np.inf)
    for k in range(N):
        b0, d1, mov, win, all_cost, _empty = decide(
            i, d, s, grid[k], grid[k + 1], ref2[k], v0dc, ep
        )
        idx = audit
        cost = all_cost[idx]
        for r in range(4):
            FM[k, :, r] = np.where(mov[idx] == r, cost, np.inf).min(1)
        for r in range(3):
            threshold[k, :, r] = np.where(mov[idx] <= r, cost, np.inf).min(1)
        counts[k] = mov[ix, win]
        i = i + (T / L)[:, None] * b0
        d = d1
        s = win
    rows = []
    for h, j in enumerate(audit):
        for a, b in (
            [(22000, N), (10000, 12000), (20000, 22000)] if c[j] == 3 else [(20000, N)]
        ):
            kk = np.arange(a - 2, b - 2)
            target = round(7.405416666666667 * 1000 * 12 * len(kk) * T)
            star = np.sort(threshold[kk, h].ravel())[-target - 1]
            F = FM[kk, h]
            M = np.arange(4)
            good = F <= star
            chosen = good.argmax(axis=1)
            assert chosen.sum() <= target
            # For each allowed group j, find the first beta at which a forbidden cheaper-m group beats j.
            # F is conditional excess cost per switch count. beta=lambda_sw/6.
            limit = np.full_like(F, np.inf)
            for u in range(1, 4):
                for l in range(u):
                    mask = good[:, u] & (~good[:, l])
                    limit[mask, u] = np.minimum(
                        limit[mask, u], (F[mask, l] - F[mask, u]) / (u - l)
                    )
            lim = np.where(good, limit, -np.inf).max(1)
            beta = lim.min()
            assert beta > 0 and np.isfinite(beta)
            # All ties allowed. 1e-12 favors the comparator when nearly tied.
            costs = F + beta * M
            tied = costs <= costs.min(1)[:, None] + 1e-12
            assert (tied & good).any(1).all()
            lower = tied.argmax(1).sum()
            allowed = (tied & good).argmax(1).sum()
            # Can chosen be supported by ANY beta >=0? solve pairwise half-lines.
            ft = F[np.arange(len(F)), chosen]
            left = np.zeros_like(ft)
            right = np.full_like(ft, np.inf)
            for l in range(4):
                v = chosen < l
                left[v] = np.maximum(left[v], (ft[v] - F[v, l]) / (l - chosen[v]))
                v = chosen > l
                right[v] = np.minimum(right[v], (F[v, l] - ft[v]) / (chosen[v] - l))
            unsupported = int((left > right + 1e-12).sum())
            actual = int(counts[kk, j + 1].sum())
            rows.append(
                {
                    "test": cases[c[j]],
                    "start_s": round(a * T, 4),
                    "budget": target,
                    "eps_frozen": star,
                    "on_at_star": chosen.sum(),
                    "lambda_sw_upper": beta * 6,
                    "limiting_decision_s": round(kk[lim.argmin()] * T, 6),
                    "weighted_lower_conservative": lower,
                    "weighted_lower_with_cap": allowed,
                    "weighted_over_budget_lower": allowed - target,
                    "unsupported": unsupported,
                    "P2_tuned_on": int(counts[kk, j].sum()),
                    "P2_T1_inverse_new_loop_on": actual,
                    "delta_T1_inverse_vs_target": actual - target,
                }
            )
    save(out / "separation.csv", rows)
    print("Checked", len(rows), "frozen windows.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Use python simulate.py NEW_DIRECTORY with assertions enabled")
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=False)
    forks(folder)
    separation(folder)
