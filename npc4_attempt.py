"""Bounded continuous-domain attempt. Exceeding a path cap means UNKNOWN."""

from npc4_physics import signal, children, stepI, H, Q


def check(l, r):
    bin0 = 30 * H
    width = H // 10**7
    states = [(signal(0), (0, 0), 13, bin0 - width, bin0 + width, 0)]
    for k in range(2000):
        out = []
        for i, d, s, a, b, c in states:
            y, z = stepI(i, d, k, s, (l, r))
            for m, t, L, U in children(i, d, s, k, a, b):
                if c + m > 1777:
                    return k + 1, "possible overspend"
                out.append((y, z, t, L, U, c + m))
                if len(out) > 64:
                    return k + 1, "path cap"
        assert out
        states = out
    return 2000, "proved"


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    for status in ["path cap", "possible overspend", "proved"]:
        if status == "path cap":
            results = []
            for j in range(64):
                l = Q(7, 10) + Q(3 * j, 320)
                results.append(check(l, l + Q(3, 320)))
        v = [k for k, s in results if s == status]
        print(status, len(v), (min(v), max(v)) if v else "-")
