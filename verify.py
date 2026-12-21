"""Check the archived tables or compare a new run with the archive."""

import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
B = 1777


def load(folder, name):
    with (folder / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(folder):
    forks = load(folder, "forks.csv")
    parts = load(folder, "prefix.csv")
    sep = load(folder, "separation.csv")

    def key(r):
        return (r["policy"], r["future"], int(r["offset"]))

    by_key = {key(r): r for r in forks}
    assert len(forks) == len(by_key) == 93 and len(parts) == 93 * 9 and len(sep) == 9
    for r in forks:
        v = int(r["decision"])
        assert int(r["historical"]) + int(r["up"]) - int(r["down"]) == v
        assert v - B == int(r["excess"]) and abs(v - int(r["gate"])) <= 3
        assert (v > B) == bool(r["first_over_k"])
    for policy in ("Fixed", "Roll", "B"):
        group = [r for r in forks if r["policy"] == policy]
        assert len(group) == 31 and len({r["x"] for r in group}) == 1
    for branch, expected in [
        ("down", 1694),
        ("small", 1866),
        ("stairs", 2357),
        ("ramp", 2518),
    ]:
        row = by_key[("B", branch, 1)]
        assert int(row["decision"]) == expected and int(row["historical"]) == B
        assert row["reset"] == "0" and row["constant"] == "1"
    for r in parts:
        match = by_key[key(r)]
        for target in ("decision", "gate"):
            assert (
                int(r[target + "_min"]) <= int(match[target]) <= int(r[target + "_max"])
            )
    for r in sep:
        assert (
            int(r["on_at_star"])
            <= int(r["budget"])
            < int(r["weighted_lower_conservative"])
        )
    assert sep[0]["test"] == "T1" and int(sep[0]["unsupported"]) == 952
    for name in ("forks.csv", "prefix.csv", "separation.csv"):
        if load(folder, name) != load(BASE, name):
            raise ValueError(
                f"{name} differs from the archived rows. Check NumPy, CPU and floating-point decisions."
            )
    print("Verified 93 continuations, 837 prefix bounds, and 9 frozen windows.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) > 2:
        raise SystemExit("Use python verify.py [directory] with assertions enabled")
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
