"""Extract three witness windows from Points.lean. Lean checks every listed rise."""
from pathlib import Path
from argparse import ArgumentParser
import re

root = Path(__file__).resolve().parents[1]


def window(packed):
    def at(a):
        return "".join(("0011", "0110", "1100")[a // k % 3] for k in (9, 3, 1))
    prev = at(22)
    events = [[] for _ in range(12)]
    for t in range(4000):
        a = packed >> (5*t) & 31
        if a >= 27:
            raise ValueError("Invalid level code")
        curr = at(a)
        for i, (u, v) in enumerate(zip(prev, curr)):
            if (u, v) == ("0", "1"):
                events[i].append(t)
        prev = curr
    candidates = []
    for g, ticks in enumerate(events):
        start = 0
        for end, tick in enumerate(ticks):
            while tick - ticks[start] >= 2000:
                start += 1
            candidates.append((end+1-start, -tick, -g, ticks[start:end+1]))
    n, neg_t, neg_g, ticks = max(candidates)
    return n, -neg_g, max(0, -neg_t - 1999), ticks


def generate():
    source = (root / "Npc" / "Points.lean").read_text(encoding="utf8")
    out = """import Npc.Window
import Npc.Points

/- Reproducible from scripts/export_peak.py. Only lower bounds are claimed.
   A witness specifies one gate, one start and distinct rising-edge times. -/
namespace Npc.PeakLower
open Npc.Data Npc.Window
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

theorem overflowAt {w h : Nat} {b : Burst}
    (valid : b.g < 12 ∧ b.first ≤ 2000 ∧ b.ticks.length = h + 1)
    (sorted : ordered b.first (b.first + 2000) b.ticks = true)
    (events : b.ticks.all (hit w b.g) = true) : ¬ EachLimit w h := by
  intro limit
  have c := limit b.g valid.1 b.first valid.2.1
  have enough := many sorted events
  rw [valid.2.2] at enough
  omega

"""
    for word, n in [(1,148), (5,148), (6,147)]:
        s = re.search(rf"def word{word} : Nat := (0x[0-9a-f]+)", source)
        if s is None:
            raise ValueError(f"Missing packed command word{word}")
        k, g, start, ticks = window(int(s[1],16))
        if n != k:
            raise ValueError(f"Peak changed for word{word}")
        parts = [", ".join(map(str,ticks[j:j+18])) for j in range(0,n,18)]
        out += f"def witness{word} : Burst := ⟨{g}, {start}, [\n  " + ",\n  ".join(parts) + "]⟩\n"
        out += f"""theorem peak{word} : ¬ EachLimit word{word} {k-1} := by
  apply overflowAt (b := witness{word}) <;> decide +kernel

"""
    out += """theorem from_high : ∀ p ∈ points, ∀ h, EachLimit p.word.high h → p.dev ≤ h := by
  intro p hp h ok
  simp only [points, List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with rfl|rfl|rfl|rfl|rfl|rfl
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak5 (weaken ok (by omega))
  · change 147 ≤ h
    exact Nat.le_of_not_gt fun lt => peak6 (weaken ok (by omega))
  · change 147 ≤ h
    exact Nat.le_of_not_gt fun lt => peak6 (weaken ok (by omega))

end Npc.PeakLower
"""
    return out


if __name__ == "__main__":
    opts = ArgumentParser(description=__doc__)
    opts.add_argument("--check", action="store_true")
    path = root / "Npc" / "PeakLower.lean"
    code = generate()
    if opts.parse_args().check:
        if path.read_text(encoding="utf8") != code:
            raise SystemExit("PeakLower.lean does not match Points.lean")
    else:
        path.write_text(code,encoding="utf8")
    print("PeakLower.lean matches Points.lean")
