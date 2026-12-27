"""Run the M2 report checks from the repository or its Zenodo companion archive."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
QUICK = [
    "M2/check_m2.py", "M2/evidence.py",
    "note11/frozen.py", "note11/support.py", "note11/edge_cases.py",
    "note11/benchmark.py", "note12/certificate.py test", "note12/sharp.py",
    "note13/unique.py", "note13/tiers.py", "note13/transfer_check.py", "note13/choice.py",
    "note14/race.py 20", "note14/stress.py",
]
EXTENDED = [
    "note11/certify.py --entry --cross", "note11/transfer.py",
    "note13/tube.py", "note13/endpoints.py", "note13/iff.py", "note13/pulse.py",
    "note14/confirm.py",
]
REPLAY = [
    "note13/unique.py replay", "note13/tables.py base.csv.gz",
]

def main():
    if not __debug__ or sys.version_info < (3,10):
        raise SystemExit("Use Python 3.10+ with assertions enabled. Remove -O and PYTHONOPTIMIZE.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("group", choices=["quick","extended","replay"], default="quick", nargs="?",
                   help="Each group runs separately. The replay group is CPU intensive.")
    args = p.parse_args()
    checks = {"quick":QUICK, "extended":EXTENDED, "replay":REPLAY}[args.group]
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    for i, cmd in enumerate(checks,1):
        print(f"\n[{i}/{len(checks)}] {cmd}", flush=True)
        subprocess.run([sys.executable, "-B", "-u", *cmd.split()], cwd=ROOT, env=env, check=True)
    print(f"PASS {args.group}: {len(checks)} checks", flush=True)

if __name__ == "__main__":
    main()
