import Npc.Blocks

/- Section 5.3. Scale the error energy by d * 10^54. Thus a bound on
the RMS written in units of 10^-27 A has a purely integral square test.
Here vBin = floor(v), qBin = floor(10000 w / 6), for nonnegative weights.
The bins only select which bound to use. They never round a controller. -/
namespace Npc.Envelope
open Npc.Data
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

def lo : Nat := 2159365559697741 * 10^12
def hi : Nat := 2159365559697742 * 10^12
def cutoff : Nat := 2159365560 * 10^18
def lowerEndpoint : Nat := 2159365559697741293274750053
def upperEndpoint : Nat := 2159365559697741293274750054
def units (d : Nat) := d * 10^54
def rmsBound (d amp : Nat) := d * (6000 * amp * amp)

theorem rms_mono (d : Nat) {x y : Nat} (h : x ≤ y) :
    rmsBound d x ≤ rmsBound d y :=
  Nat.mul_le_mul_left _ (Nat.mul_le_mul (Nat.mul_le_mul_left _ h) h)

theorem rms_strict {d : Nat} (hd : 0 < d) {x y : Nat} (h : x < y) :
    rmsBound d x < rmsBound d y := by
  apply Nat.mul_lt_mul_of_pos_left _ hd
  apply Nat.lt_of_le_of_lt (Nat.mul_le_mul_right x (Nat.mul_le_mul_left 6000 (Nat.le_of_lt h)))
  exact Nat.mul_lt_mul_of_pos_left h (Nat.mul_pos (by decide) (by omega))

theorem cutoff_ticks :
    (6000 * cutoff * cutoff * 10^7 + (10^54-1)) / 10^54 = 279771577303 ∧
    6000 * cutoff * cutoff < 27978 * 10^54 ∧
    lo ≤ lowerEndpoint ∧ upperEndpoint ≤ hi ∧ hi < cutoff := by decide +kernel

def band (x y : Nat) : Prop :=
  x < 280 ∧ y < 130 ∧ (x < 1 → y < 40) ∧ (x < 2 → y < 46) ∧
    (x < 3 → y < 50) ∧ (x < 6 → y < 58)

/-- The external block checker must justify these pointwise inequalities.
    No sum or global optimality is assumed. Whole-unit lower bounds are
    rounded down, so weak comparison suffices. -/
inductive Dominates (d : Nat) : List Nat → List Nat → Prop where
  | nil : Dominates d [] []
  | cons {a b : Nat} {as bs : List Nat} :
    a * units d ≤ b → Dominates d as bs → Dominates d (a::as) (b::bs)

theorem Dominates.sum_le {d : Nat} {xs ys : List Nat} (h : Dominates d xs ys) :
    xs.sum * units d ≤ ys.sum := by
  induction h with
  | nil => simp
  | cons h _ ih => simp only [List.sum_cons, Nat.add_mul]; exact Nat.add_le_add h ih

def Applies (x y : Nat) (a : List Nat) : Prop :=
  (x < 1 ∧ 40 ≤ y ∧ a = rates0) ∨ (x < 2 ∧ 46 ≤ y ∧ a = rates1) ∨
  (x < 3 ∧ 50 ≤ y ∧ a = rates2) ∨ (x < 6 ∧ 58 ≤ y ∧ a = rates3) ∨
  (280 ≤ x ∧ a = rates4) ∨ (6 ≤ x ∧ 130 ≤ y ∧ a = rates5)

def BlockInputs (d x y energy : Nat) : Prop :=
  ∀ a, Applies x y a → ∃ slices, Dominates d a slices ∧ slices.sum ≤ energy

theorem small_sums : rates0.sum = 29385 ∧ rates1.sum = 29363 ∧ rates2.sum = 29546 ∧
    rates3.sum = 28815 ∧ rates4.sum = 28886 ∧ rates5.sum = 29113 := by
  have h := block_sums.1
  simpa only [rates, List.map_cons, List.map_nil, List.cons.injEq, and_true] using h

theorem region {d x y e : Nat} (hd : 0 < d) (b : BlockInputs d x y e)
    (le : e ≤ rmsBound d cutoff) : band x y := by
  have gap : rmsBound d cutoff < 28815 * units d := by
    unfold rmsBound units
    rw [Nat.mul_left_comm 28815]
    exact Nat.mul_lt_mul_of_pos_left (by decide +kernel) hd
  have no : ∀ a, Applies x y a → 28815 ≤ a.sum → False := by
    intro a h ha
    obtain ⟨slices, dom, sl⟩ := b a h
    exact (Nat.not_le_of_lt gap)
      (Nat.le_trans (Nat.mul_le_mul_right _ ha) (Nat.le_trans dom.sum_le (Nat.le_trans sl le)))
  obtain ⟨h0,h1,h2,h3,h4,h5⟩ := small_sums
  have s0 : x < 1 → y < 40 := fun t => Nat.lt_of_not_le (fun v =>
    no rates0 (.inl ⟨t,v,rfl⟩) (by omega))
  have s1 : x < 2 → y < 46 := fun t => Nat.lt_of_not_le (fun v =>
    no rates1 (.inr (.inl ⟨t,v,rfl⟩)) (by omega))
  have s2 : x < 3 → y < 50 := fun t => Nat.lt_of_not_le (fun v =>
    no rates2 (.inr (.inr (.inl ⟨t,v,rfl⟩))) (by omega))
  have s3 : x < 6 → y < 58 := fun t => Nat.lt_of_not_le (fun v =>
    no rates3 (.inr (.inr (.inr (.inl ⟨t,v,rfl⟩)))) (by omega))
  have sx : x < 280 := Nat.lt_of_not_le (fun v =>
    no rates4 (.inr (.inr (.inr (.inr (.inl ⟨v,rfl⟩))))) (by omega))
  have sy : y < 130 := by
    by_cases t : x < 6
    · have := s3 t; omega
    · exact Nat.lt_of_not_le (fun v =>
        no rates5 (.inr (.inr (.inr (.inr (.inr ⟨by omega,v,rfl⟩))))) (by omega))
  exact ⟨sx,sy,s0,s1,s2,s3⟩

end Npc.Envelope
