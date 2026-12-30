"""Check or refresh just the delimited grid inputs of Npc/GridData.lean.

Uses only the six integer range tables and the three per-device peaks for each
history. No reported point totals, robustness counts or hashes enter the proof.
"""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAN = ROOT / "Npc" / "GridData.lean"
BEGIN = "-- BEGIN SIX.JSON INPUT"
END = "-- END SIX.JSON INPUT"


def nat(x):
    if type(x) is not int or x < 0:
        raise ValueError("Expected a nonnegative integer")
    return x


def generate(path):
    raw = path.read_bytes()
    cells = json.loads(raw)["cells"]
    if len(cells) != 6:
        raise ValueError("Expected exactly six joint command histories")
    out = [BEGIN, "-- Source file SHA-256 " + hashlib.sha256(raw).hexdigest()]
    peaks = []
    for n, cell in enumerate(cells, 1):
        intervals = []
        for key, pair in sorted(cell["ranges"].items(), key=lambda p: int(p[0])):
            y = nat(int(key))
            lo, hi = map(nat, pair)
            if str(y) != key or lo > hi:
                raise ValueError("Malformed row")
            intervals.append(f"⟨{y}, {lo}, {hi}⟩")
        if [c["h"] for c in cell["cases"]] != [7, 13, 10]:
            raise ValueError("Unexpected scenario order")
        peaks.append(", ".join(str(nat(c["M_dev"])) for c in cell["cases"]))
        out.append(f"def grid{n} : List Row := [" + ",\n  ".join(intervals) + "]")
    out.append("def histories : List (List Nat × List Row) := [")
    out.append(",\n".join(f"  ([{peak}], grid{n})" for n, peak in enumerate(peaks, 1)) + "]")
    return "\n".join(out + [END])


if __name__ == "__main__":
    default = ROOT / "data" / "six.json"
    if not default.is_file():
        default = ROOT.parent / "p2review42" / "portable" / "six.json"
    p = ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, nargs="?", default=default)
    p.add_argument("--write", action="store_true", help="Explicitly refresh the Lean input block")
    args = p.parse_args()
    old = LEAN.read_text(encoding="utf8")
    assert old.count(BEGIN) == old.count(END) == 1
    updated = old[:old.index(BEGIN)] + generate(args.input) + old[old.index(END)+len(END):]
    if args.write:
        LEAN.write_text(updated, encoding="utf8")
    elif old != updated:
        raise SystemExit("Input mismatch. Review six.json and the Lean block before proceeding.")
    print("GridData.lean inputs match", args.input)
