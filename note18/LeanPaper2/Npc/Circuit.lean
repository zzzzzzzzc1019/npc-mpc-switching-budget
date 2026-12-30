import Npc.Scale
import Npc.Window
import Npc.Points

/-!
Semantic bridge between the radix-32 command strings, the one-step latch,
the exact rational plant, and the window counters. A packed command is a
possible input to the plant. Whether any given weights generate it is a
separate controller-realization question.
-/
namespace Npc.Circuit

open Npc.Scale (Reference Plant Command Phase)
open Npc.Data (Joint)

def word (j : Joint) : Plant → Nat
  | .low => j.low
  | .nominal => j.nom
  | .high => j.high

/-- Base-three phase digits 0,1,2 correspond to levels -1,0,+1. -/
def decode (id : Nat) (p : Phase) : Fin 3 :=
  let divisor := if p.val = 0 then 9 else if p.val = 1 then 3 else 1
  ⟨(id / divisor) % 3, Nat.mod_lt _ (by decide)⟩

def latched (packed : Nat) : Nat → Nat
  | 0 => 22
  | t+1 => Window.cmd packed t

def applied (packed : Nat) : Nat → Command := fun t => decode (latched packed t)

theorem initial_latch (w : Nat) :
    (applied w 0 0).val = 2 ∧ (applied w 0 1).val = 1 ∧ (applied w 0 2).val = 1 :=
  by
    simp only [applied, latched]
    decide

theorem next_latch (w k : Nat) :
    applied w (k+1) = decode (Window.cmd w k) := rfl

/-- The counting convention uses the same transition as the physical latch. -/
theorem hit_latch (w g k : Nat) :
    Window.hit w g k =
      (Window.gate g (latched w (k+1)) && !(Window.gate g (latched w k))) := by
  cases k <;> rfl

def adjacent (a b : Command) : Prop :=
  ∀ j, (a j).val ≤ (b j).val + 1 ∧ (b j).val ≤ (a j).val + 1

/-- The bound on the digit is essential because arbitrary five-bit digits
    include 27 through 31, which are not physical commands. -/
def legal (w : Nat) : Prop :=
  ∀ t, t < 4000 → Window.cmd w t < 27 ∧ adjacent (applied w t) (applied w (t+1))

def totalCount (w t : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => totalCount w t n + Window.count (Window.hit w n) t

def totalOK (w limit : Nat) : Prop :=
  ∀ start, start ≤ 2000 →
    totalCount w (start+2000) 12 ≤ totalCount w start 12 + limit

theorem each_implies_total {w h : Nat} (ok : Window.EachLimit w h) :
    totalOK w (12*h) := by
  intro start hs
  have acc (n : Nat) (hn : n ≤ 12) :
      totalCount w (start+2000) n ≤ totalCount w start n + n*h := by
    induction n with
    | zero => simp [totalCount]
    | succ n ih =>
      have before := ih (by omega)
      have leg := ok n hn start hs
      rw [totalCount, totalCount, Nat.succ_mul]
      omega
  exact acc 12 (by decide)

theorem schemeII_total {w : Nat} (ok : Window.EachLimit w 148) :
    totalOK w 1777 := by
  intro start hs
  have bound := each_implies_total ok start hs
  omega

/-- Voltage ceiling in units of 10^-24 V. The rational state is not rounded. -/
def voltageOK (r : Reference) (s : Plant) (w volt24 : Nat) : Prop :=
  ∀ t, 2 ≤ t → t ≤ 4001 →
    let d := (Scale.trace s r (applied w) t).d
    d.num.natAbs * 10^24 ≤ volt24 * d.den

def physicalAt (ref : Reference) (j : Joint) (total volt24 : Nat) : Prop :=
  ∀ s, legal (word j s) ∧ totalOK (word j s) total ∧
    voltageOK ref s (word j s) volt24

/-- Scheme I physical conditions. Device caps are intentionally separate. -/
def physical (r : Reference) (j : Joint) : Prop :=
  physicalAt r j 1777 (8 * 10^24)

theorem to_physical {ref : Reference} {j : Joint} {total volt24 : Nat}
    (h : physicalAt ref j total volt24) (ht : total ≤ 1777) (hv : volt24 ≤ 8 * 10^24) :
    physical ref j := by
  intro s
  obtain ⟨hl, hm, hd⟩ := h s
  refine ⟨hl, ?_, ?_⟩
  · intro k hk
    exact Nat.le_trans (hm k hk) (Nat.add_le_add_left ht _)
  · intro t ht₁ ht₂
    exact Nat.le_trans (hd t ht₁ ht₂) (Nat.mul_le_mul_right _ hv)

theorem voltage_at_eight (r : Reference) (s : Plant) (w : Nat) :
    voltageOK r s w (8 * 10^24) ↔
    ∀ t, 2 ≤ t → t ≤ 4001 →
      let d := (Scale.trace s r (applied w) t).d
      d.num.natAbs ≤ 8 * d.den := by
  have hp : 0 < (10:Nat)^24 := by decide
  constructor
  · intro ok t a b
    have h := ok t a b
    dsimp only at h ⊢
    rw [Nat.mul_right_comm 8] at h
    exact Nat.le_of_mul_le_mul_right h hp
  · intro ok t a b
    dsimp only
    rw [Nat.mul_right_comm 8]
    exact Nat.mul_le_mul_right _ (ok t a b)

noncomputable def energy (ref : Reference) (s : Plant) (w : Nat) : Nat :=
  (Scale.energy_scaled s ref (applied w)).code

def sameCommands (u v : Nat) : Prop :=
  ∀ k, k < 4000 → Window.cmd u k = Window.cmd v k

theorem trace_eq {u v : Nat} (same : sameCommands u v) (r : Reference) (s : Plant)
    (t : Nat) (ht : t ≤ 4001) :
    Scale.trace s r (applied u) t = Scale.trace s r (applied v) t := by
  induction t with
  | zero => rfl
  | succ t ih =>
    have ha : applied u t = applied v t := by
      cases t with
      | zero => rfl
      | succ k => rw [next_latch, next_latch, same k (by omega)]
    rw [Scale.trace, Scale.trace, ih (by omega), ha]

theorem voltage_eq {u v : Nat} (same : sameCommands u v) (r : Reference)
    (s : Plant) (d : Nat) : voltageOK r s u d ↔ voltageOK r s v d := by
  constructor
  · intro h t a b
    rw [← trace_eq same r s t b]
    exact h t a b
  · intro h t a b
    rw [trace_eq same r s t b]
    exact h t a b

private theorem code_eq {x y : Scale.Q} {d : Nat}
    (hx : x.NatDen d) (hy : y.NatDen d) (same : x = y) : hx.code = hy.code := by
  subst y
  exact hx.unique hy.represents

/-- All 4000 input digits suffice. The possibly unused high bits of the
    packed integer have no bearing on the 2000-state scoring window. -/
theorem energy_eq {u v : Nat} (same : sameCommands u v) (r : Reference)
    (s : Plant) : energy r s u = energy r s v := by
  have h (n : Nat) (hn : n ≤ 2000) :
      Scale.energy s r (applied u) 2002 n = Scale.energy s r (applied v) 2002 n := by
    induction n with
    | zero => rfl
    | succ n ih =>
      rw [Scale.energy, Scale.energy, ih (by omega), trace_eq same r s _ (by omega)]
  exact code_eq _ _ (h 2000 (by decide))

theorem low_energy_eq {j k : Joint} (same : j.low = k.low) (r : Reference) :
    energy r .low (word j .low) = energy r .low (word k .low) :=
  congrArg (energy r .low) same

end Npc.Circuit
