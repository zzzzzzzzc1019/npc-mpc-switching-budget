"""Lower bounds on current RMSE from line differences of the reduced NPC plant.

Run: python -B physical_floor.py --verify
No MATLAB, no closed-loop trajectories or fitted parameters, no file output.
Numerical comparisons are integer/rational, including the square-root tests.
See physical_floor.md for assumptions, proof, and the public functions.
"""
import argparse
import hashlib
from functools import lru_cache
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
from typing import NamedTuple


INPUT = Path(__file__).resolve().parents[1] / "m2_joint_r3/tails/input.txt"
if (Path(__file__).resolve().parent/'evidence/input.txt').exists():
    INPUT=Path(__file__).resolve().parent/'evidence/input.txt'
TABLE_SHA256 = "2b11b87d95cfc01df8547fc0e94d9c97f480eee3f86201429b2081a919bad911"
N = 2000
DEN = 90000 * 10**8
SPLIT = 10**7
GRID_Q = 10**6


def reference(path=INPUT):
    """Only states 2002..4001 enter the proof. Row 0 of input.txt is unused."""
    lines = Path(path).read_bytes().splitlines()
    check = hashlib.sha256(b"\n".join(lines[2003:4003])).hexdigest()
    if check != TABLE_SHA256:
        raise ValueError("Unexpected synthetic reference table")
    rr = [tuple(map(int, s.split())) for s in lines[2003:4003]]
    if len(lines) != 4003 or len(rr) != N:
        raise ValueError("Missing reference states")
    if any(len(x) != 3 or sum(x) or max(map(abs, x)) > 82 * 10**8 for x in rr):
        raise ValueError("Expected exact three-phase zero-sum references in 1e-8 A")
    return rr


def _numpy_minima(rr, n, p, ell10):
    """Exact closest point on A2. Split squares before int64 summation."""
    import numpy as np
    ref = np.asarray(rr, dtype=np.int64)
    t = (ref - np.roll(ref, -1, axis=1)).reshape(-1, n, 3)
    phi = 999 * (np.cumsum(t, axis=1) - t) + 1378 * ell10 * (t[:, :1] - t)
    # For each candidate grid offset, choose the nearest integer triple
    # with zero sum. All squared distances use the same denominator DEN**2.
    d = np.arange(p*p, dtype=np.int64)
    offset = np.stack((d % p, d // p, -(d % p + d // p)), axis=1) * (DEN // p)
    result = []
    for block in phi:
        best = None
        for start in range(0, p*p, 128):
            residue = np.sort((block[None] + offset[start:start+128, None]) % DEN,
                              axis=-1)
            need = residue.sum(axis=2) // DEN
            dist = np.where(np.arange(3) >= 3 - need[:, :, None], DEN-residue, residue)
            hi, lo = np.divmod(dist, SPLIT)
            pieces = [(z.sum(axis=(1, 2))).tolist() for z in (hi*hi, hi*lo, lo*lo)]
            # Convert to Python integers BEFORE multiplying back by SPLIT.
            val = min((a*SPLIT + 2*b)*SPLIT + c for a, b, c in zip(*pieces))
            best = val if best is None else min(best, val)
        result.append(best)
    return result


def _direct_minima(rr, n, p, ell10):
    """Second implementation. Python integers, recursive drift, no sorting."""
    result = []
    for k in range(0, len(rr), n):
        x = y = 0
        points = []
        for j in range(k, k+n):
            points.append((x, y))
            if j == k+n-1:
                break
            a, b, c = rr[j]
            A, B, C = rr[j+1]
            x += 999*(a-b) + 1378*ell10*((a-b)-(A-B))
            y += 999*(b-c) + 1378*ell10*((b-c)-(B-C))
        best = None
        for u in range(0, DEN, DEN//p):
            for v in range(0, DEN, DEN//p):
                cost = 0
                for x, y in points:
                    a = (x+u) % DEN
                    b = (y+v) % DEN
                    # The first two nearest residuals are each the floor or
                    # ceiling choices. The third is forced by their sum.
                    ca, cb = a-DEN, b-DEN
                    cost += min(a*a+b*b+(a+b)**2, ca*ca+b*b+(ca+b)**2,
                                a*a+cb*cb+(a+cb)**2, ca*ca+cb*cb+(ca+cb)**2)
                    if best is not None and cost >= best:
                        break
                if best is None or cost < best:
                    best = cost
        result.append(best)
    return result


def _sqrt_floor(x, scale):
    return isqrt(x.numerator * scale**2 // x.denominator)


def _sqrt_ceil(x, scale):
    t = _sqrt_floor(x, scale)
    return t + int(t*t * x.denominator < scale**2 * x.numerator)


def _paid_numpy(rr, n, p, ell10, price_units):
    """Offsets in batches of p**2; exact integer Bellman recursion on rounded costs."""
    import numpy as np
    ref = np.asarray(rr, dtype=np.int64)
    t = (ref - np.roll(ref, -1, axis=1)).reshape(-1, n, 3)
    phi = 999*(np.cumsum(t, axis=1)-t) + 1378*ell10*(t[:, :1]-t)
    d = np.arange(p*p, dtype=np.int64)
    offsets = np.stack((d % p, d // p, -(d % p + d // p)), axis=1)*(DEN//p)
    eye = np.eye(3, dtype=np.int64)
    add = np.stack((0*eye, eye, 1-eye))
    minima = []
    for block in phi:
        X = block[None] + offsets[:, None]
        fl = X // DEN
        Y = fl[:, :, None, :] + add[-fl.sum(axis=2)]
        dist = np.abs(X[:, :, None, :] - DEN*Y) // (DEN//GRID_Q)
        stage = (dist*dist).sum(axis=3)
        values = [stage[:, 0, :, None] + stage[:, 1, None, :] for _ in price_units]
        for j in range(2, n):
            delta = (Y[:, j-2, :, None, None, :] - 2*Y[:, j-1, None, :, None, :]
                     + Y[:, j, None, None, :, :])
            turns = np.abs(delta).sum(axis=4)
            for h, mu in enumerate(price_units):
                values[h] = (stage[:, j, None, :]
                             + (values[h][:, :, :, None]+mu*turns).min(axis=1))
        minima.append(tuple(int(z.min()) for z in values))
    return minima


def _paid_direct(rr, n, p, ell10, price_units):
    """Python big integers, reverse-time recursion, separate candidate construction."""
    # Enumerate possible first and second coordinate roundings. The third is
    # forced by the zero-sum condition. Repeated labels are unnecessary.
    add = [tuple((a, b, c-a-b) for a in (0, 1) for b in (0, 1)
                 if c-a-b in (0, 1)) for c in (0, 1, 2)]

    @lru_cache(maxsize=4096)
    def fee(i, j, k, a, b, c):
        arcs = [abs(a+x[0]-2*y[0]+z[0]) + abs(b+x[1]-2*y[1]+z[1])
                + abs(c+x[2]-2*y[2]+z[2])
                for x in add[i] for y in add[j] for z in add[k]]
        return tuple(tuple(cost*mu for cost in arcs) for mu in price_units)

    minima = []
    for start in range(0, len(rr), n):
        x = y = 0
        points = []
        for j in range(start, start+n):
            points.append((x, y))
            if j == start+n-1:
                break
            a, b, c = rr[j]
            A, B, C = rr[j+1]
            x += 999*(a-b) + 1378*ell10*((a-b)-(A-B))
            y += 999*(b-c) + 1378*ell10*((b-c)-(B-C))
        best = [None] * len(price_units)
        for u in range(0, DEN, DEN//p):
            for v in range(0, DEN, DEN//p):
                data = []
                for a, b in reversed(points):
                    i, x = divmod(a+u, DEN)
                    j, y = divmod(b+v, DEN)
                    k, z = divmod(-a-u-b-v, DEN)
                    t = -i-j-k
                    vals = [sum((abs(r-DEN*h)//(DEN//GRID_Q))**2
                                for r, h in zip((x, y, z), inc)) for inc in add[t]]
                    data.append((i, j, k, t, vals))
                last = [[x+y for x in data[0][4] for y in data[1][4]]
                        for _ in price_units]
                for j in range(2, n):
                    a,b,c,t,x = data[j-2]
                    d,e,f,q,y = data[j-1]
                    g,h,i,r,z = data[j]
                    fees = fee(t, q, r, a-2*d+g, b-2*e+h, c-2*f+i)
                    nx, ny, nz = len(x), len(y), len(z)
                    m = ny*nz
                    for l, costs in enumerate(fees):
                        old = last[l]
                        new = [z[k%nz]+old[k//nz]+costs[k] for k in range(m)]
                        for t0 in range(1, nx):
                            for k in range(m):
                                value = z[k%nz]+old[t0*ny+k//nz]+costs[t0*m+k]
                                if value < new[k]:
                                    new[k] = value
                        last[l] = new
                for h, vals in enumerate(last):
                    value = min(vals)
                    if best[h] is None or value < best[h]:
                        best[h] = value
        minima.append(tuple(best))
    return minima


class Floor(NamedTuple):
    ell10: int
    n: int
    p: int
    grid_cost: F
    relaxed_cost: F
    intercept_squared: F
    slope_squared: F

    def lower_nA(self, D):
        """A conservative integer number of nanoamperes, rounded downward."""
        d = F(str(D))
        if d < 0:
            raise ValueError("D cannot be negative")
        x = self.intercept_squared
        y = self.slope_squared * d**2
        scale = 10**15
        hi = _sqrt_ceil(y, scale)
        return max(0, (_sqrt_floor(x, scale) - hi) // 10**6)

    def required_nV(self, R_limit):
        """NECESSARY voltage-difference limit in nV, rounded downward."""
        r = F(str(R_limit))
        if r < 0:
            raise ValueError("Negative current limit")
        scale = 10**21
        numerator = _sqrt_floor(self.intercept_squared, scale) - scale*r
        denominator = _sqrt_ceil(self.slope_squared, scale)
        return max(0, (10**9*numerator) // denominator)

    def excludes(self, D, R_limit):
        """Test the STRICT inequality lower bound > current limit exactly."""
        d, r = F(str(D)), F(str(R_limit))
        if min(d, r) < 0:
            raise ValueError("Negative limits")
        y = self.slope_squared * d**2
        t = self.intercept_squared - r*r - y
        return t > 0 and t*t > 4*r*r*y


def _spec(n, p, ell10):
    if not all(type(x) is int for x in (n, p, ell10)):
        raise ValueError("Expected integer block length, mesh, and ell10")
    if n < 2 or N % n or p < 1 or p > 128 or DEN % p or ell10 not in (7, 10, 13):
        raise ValueError("Use n dividing 2000, p dividing 9e12 up to 128, ell10=7,10,13")
    if n*n-1 > 6*1378*ell10:
        raise ValueError("Norm condition does not hold for this block length")


def _certificate(n, p, ell10, grid, debit=0):
    cost = max(F(0), grid - F(2*N, 3*p*p) - debit)
    alpha = F(10, 1378*ell10)
    a = (9000*alpha)**2 * cost / (9*N)
    b = alpha**2 * (n*n-1) / 216
    return Floor(ell10, n, p, grid, cost, a, b)


def certify(n=80, p=32, ell10=7, verify=False, path=INPUT):
    """Certificate for the stated reduced model at ell=ell10/10.

    Optional --verify recomputes each block with the second implementation.
    The certifying number applies to ALL action sequences satisfying |d|<=D.
    """
    _spec(n, p, ell10)
    rr = reference(path)
    try:
        vals = _numpy_minima(rr, n, p, ell10)
    except ImportError:
        if verify:
            raise RuntimeError("The two-implementation check requires NumPy")
        vals = _direct_minima(rr, n, p, ell10)
    if verify and vals != _direct_minima(rr, n, p, ell10):
        raise ArithmeticError("The two exact implementations disagree")
    return _certificate(n, p, ell10, F(sum(vals), DEN**2))


class Price(NamedTuple):
    ell10: int
    n: int
    p: int
    mu: F
    grid_lower: F

    def at(self, B):
        if type(B) is not int or B < 0:
            raise ValueError("Expected nonnegative integer B")
        return _certificate(self.n, self.p, self.ell10, self.grid_lower, 2*self.mu*B)

    def necessary_B(self, D, R_limit):
        """First budget not excluded. 3*N+1 means even 3*N was excluded."""
        lo, hi = -1, 3*N+1
        while hi-lo > 1:
            mid = (lo+hi)//2
            if self.at(mid).excludes(D, R_limit):
                lo = mid
            else:
                hi = mid
        return hi


def priced(n=80, p=16, ell10=7, prices=("0.06", "0.10", "0.124"),
           verify=False, path=INPUT):
    """Compute once and reuse for arbitrary integer budgets and voltage limits."""
    _spec(n, p, ell10)
    if p > 32:
        raise ValueError("Paid grid p restricted to <=32 for memory")
    units = [F(str(mu))*GRID_Q**2 for mu in prices]
    if not units or any(t.denominator != 1 or not 0 <= 8*t < GRID_Q**2 for t in units):
        raise ValueError("Use 0 <= price < 1/8 on the 1e-12 price lattice")
    units = list(map(int, units))
    rr = reference(path)
    try:
        vals = _paid_numpy(rr, n, p, ell10, units)
    except ImportError:
        if verify:
            raise RuntimeError("The two-implementation check requires NumPy")
        vals = _paid_direct(rr, n, p, ell10, units)
    if verify and vals != _paid_direct(rr, n, p, ell10, units):
        raise ArithmeticError("Forward and reverse recursions disagree")
    return [Price(ell10, n, p, F(mu, GRID_Q**2), F(sum(col), GRID_Q**2))
            for mu, col in zip(units, zip(*vals))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--n", type=int, nargs="+", default=[40, 80])
    parser.add_argument("--p", type=int, default=32)
    parser.add_argument("--ell10", type=int, default=7)
    parser.add_argument("--D", nargs="+", default="5 5.5 6 6.5 7 7.5 8 8.5 9 10".split())
    parser.add_argument("--R", default="1.5")
    parser.add_argument("--budget", nargs="+", type=int)
    parser.add_argument("--budget-n", type=int, default=80)
    parser.add_argument("--budget-p", type=int, default=16)
    opt = parser.parse_args()
    certs = [certify(n, opt.p, opt.ell10, opt.verify) for n in opt.n]
    for c in certs:
        print("ell10", c.ell10, "n", c.n, "p", c.p, "grid", c.grid_cost,
              "relaxed", c.relaxed_cost, "two_checks", opt.verify)
    print("D_V", *(f"n{c.n}_A" for c in certs), "best_lower_A", "excludes_R_le", opt.R)
    for d in opt.D:
        row = [c.lower_nA(d) for c in certs]
        print(d, *(f"{x//10**9}.{x%10**9:09d}" for x in row+[max(row)]),
              any(c.excludes(d, opt.R) for c in certs))
    nv = max(c.required_nV(opt.R) for c in certs)
    print("necessary_D_V_for_R_le", opt.R, f"{nv//10**9}.{nv%10**9:09d}")
    if opt.budget is not None:
        prices = priced(opt.budget_n, opt.budget_p, opt.ell10, verify=opt.verify)
        for c in prices:
            print("paid_n", c.n, "p", c.p, "mu", c.mu, "grid_lower",
                  c.grid_lower, "two_checks", opt.verify)
        print("D_V B best_lower_A excludes_R_le", opt.R)
        for d in opt.D:
            for B in opt.budget:
                active = certs + [c.at(B) for c in prices]
                x = max(c.lower_nA(d) for c in active)
                print(d, B, f"{x//10**9}.{x%10**9:09d}",
                      any(c.excludes(d, opt.R) for c in active))
            k = max(c.necessary_B(d, opt.R) for c in prices)
            if any(c.excludes(d, opt.R) for c in certs):
                k = 3*N+1
            print("D_V", d, "necessary_B_for_R_le", opt.R,
                  k if k <= 3*N else "no_budget")


if __name__ == "__main__":
    main()
