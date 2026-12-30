import Npc.High
import Npc.Circuit
import Npc.Envelope
import Npc.PeakLower

/- Logical interface of the numerical certificate. The external obligations
are explicit propositions. No correctness assertion about a C# or Python
program is imported into Lean's trusted base. -/
namespace Npc.Terminal
open Npc.Data Npc.Envelope Npc.Window Npc.Circuit
open Npc.Scale (Reference Plant)
noncomputable section

def unit : Nat := Scale.D 4002 * Scale.D 4002
theorem unit_pos : 0 < unit := Nat.mul_pos (Scale.positive_D _) (Scale.positive_D _)

def cost (r : Reference) (t : Joint) :=
  max (energy r .low t.low) (max (energy r .high t.high) (energy r .nominal t.nom))
def optimumCandidate (r : Reference) := energy r .low r0.word.low
def cut := rmsBound unit cutoff

def Device (j : Joint) (h : Nat) :=
  EachLimit j.low h ∧ EachLimit j.high h ∧ EachLimit j.nom h

theorem Device.weaken {j : Joint} {h k : Nat} (ok : Device j h) (le : h ≤ k) :
    Device j k :=
  ⟨Window.weaken ok.1 le, Window.weaken ok.2.1 le, Window.weaken ok.2.2 le⟩

def Fits (j : Joint) : Sum Failed Point → Prop
  | .inl bad => j.high = bad.word
  | .inr p => j = p.word

def Recorded (j : Joint) := ∃ row ∈ archive, Fits j row

/-- This step needs no hypothesis about the dynamics or the continuous tree.
    A matching stored row and the measured device limit suffice. -/
theorem filter_archive {j : Joint} {h : Nat}
    (found : Recorded j) (ok : Device j h) (hh : h ≤ 149) :
    ∃ p ∈ points, j = p.word ∧ p.dev ≤ h := by
  obtain ⟨row, hr, fits⟩ := found
  cases row with
  | inl bad =>
      have allow := (ok.weaken hh).2.1
      change j.high = bad.word at fits
      rw [fits] at allow
      exact False.elim (bad.exceeded allow)
  | inr p =>
      have hp := classified hr
      change j = p.word at fits
      subst j
      exact ⟨p, hp, rfl, PeakLower.from_high p hp h ok.2.1⟩

/-- Interval soundness is an outstanding numerical proof obligation.
No optimality, equality of energies, or ordering of plants is assumed. -/
structure Enclosed (r : Reference) (p : Point) : Prop where
  voltage : ∀ s, voltageOK r s (word p.word s) p.volt24
  lo7 : rmsBound unit p.lo7 ≤ energy r .low p.word.low
  hi7 : energy r .low p.word.low ≤ rmsBound unit p.hi7
  hi13 : energy r .high p.word.high ≤ rmsBound unit p.hi13
  hi10 : energy r .nominal p.word.nom ≤ rmsBound unit p.hi10

theorem point_comparisons : ∀ p ∈ points,
    p.dev ≤ 148 ∧ 147 ≤ p.dev ∧ p.volt24 ≤ 8 * 10^24 ∧
    p.hi13 < p.lo7 ∧ p.hi10 < p.lo7 ∧
    p.lo7 = lowerEndpoint ∧ p.hi7 = upperEndpoint := by
  intro p hp
  simp only [points, List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with h|h|h|h|h|h <;> subst p <;> decide +kernel

theorem strict_worst {r : Reference} {p : Point}
    (hp : p ∈ points) (e : Enclosed r p) :
    max (energy r .high p.word.high) (energy r .nominal p.word.nom) <
      energy r .low p.word.low := by
  obtain ⟨_,_,_,h1,h2,_⟩ := point_comparisons p hp
  have a := Nat.lt_of_le_of_lt e.hi13 (rms_strict unit_pos h1)
  have b := Nat.lt_of_le_of_lt e.hi10 (rms_strict unit_pos h2)
  exact Nat.lt_of_lt_of_le (Nat.max_lt.mpr ⟨a,b⟩) e.lo7

/-- Equality follows from identical words, independently of agreement in
    the printed decimal places of the lower enclosures. -/
theorem equal_cost {r : Reference} {p : Point}
    (hp : p ∈ points) (e : Enclosed r p) : cost r p.word = optimumCandidate r := by
  unfold cost optimumCandidate
  rw [Nat.max_eq_left (Nat.le_of_lt (strict_worst hp e)), sameLow p hp]

theorem bracket {r : Reference} (e : Enclosed r r0) :
    rmsBound unit lo ≤ optimumCandidate r ∧
    optimumCandidate r ≤ rmsBound unit hi ∧ optimumCandidate r < cut := by
  have h1 : lo ≤ r0.lo7 := by decide +kernel
  have h2 : r0.hi7 ≤ hi := by decide +kernel
  have h3 : r0.hi7 < cutoff := by decide +kernel
  exact ⟨Nat.le_trans (rms_mono _ h1) e.lo7, Nat.le_trans e.hi7 (rms_mono _ h2),
    Nat.lt_of_le_of_lt e.hi7 (rms_strict unit_pos h3)⟩

end
end Npc.Terminal
