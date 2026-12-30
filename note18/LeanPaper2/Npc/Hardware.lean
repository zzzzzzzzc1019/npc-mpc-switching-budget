import Std

/-! NPC turn-on accounting for Paper 2, equations (3) and (4).

The schedule examples below only concern legal adjacent level changes and
ideal gate bits. No claim is made that the NPC optimizer selects those
commands or that the analogue current/voltage constraints hold. -/

namespace Npc.Hardware

inductive Level | neg | zero | pos deriving DecidableEq
inductive Phase | A | B | C deriving DecidableEq
inductive Device | S1 | S2 | S3 | S4 deriving DecidableEq

abbrev State := Phase → Level
abbrev Counts := Phase → Device → Nat

def adjacent : Level → Level → Prop
  | .neg, .pos | .pos, .neg => False
  | _, _ => True

def legal (s t : State) : Prop := ∀ p, adjacent (s p) (t p)

/-- Gate order S1 through S4. The three words are 0011, 0110 and 1100. -/
def gate : Level → Device → Nat
  | .neg, .S3 | .neg, .S4 => 1
  | .zero, .S2 | .zero, .S3 => 1
  | .pos, .S1 | .pos, .S2 => 1
  | _, _ => 0

def rise (u v : Level) (i : Device) := gate v i - gate u i
def sum4 (c : Device → Nat) := c .S1 + c .S2 + c .S3 + c .S4
def sum12 (c : Counts) := sum4 (c .A) + sum4 (c .B) + sum4 (c .C)
def change (u v : Level) : Nat := if u = v then 0 else 1

theorem one_leg (u v : Level) (ok : adjacent u v) :
    sum4 (rise u v) = change u v := by
  cases u <;> cases v <;> first | rfl | contradiction

theorem adjacent_change_one (u v : Level) (ok : adjacent u v) (diff : u ≠ v) :
    sum4 (rise u v) = 1 := by
  rw [one_leg u v ok]
  simp [change, diff]

def events (s t : State) : Counts := fun p => rise (s p) (t p)
def cost (s t : State) : Nat :=
  change (s .A) (t .A) + change (s .B) (t .B) + change (s .C) (t .C)

theorem step_eq (s t : State) (ok : legal s t) :
    sum12 (events s t) = cost s t := by
  unfold sum12 events cost
  rw [one_leg _ _ (ok .A), one_leg _ _ (ok .B), one_leg _ _ (ok .C)]

theorem step_le_three (s t : State) (ok : legal s t) :
    sum12 (events s t) ≤ 3 := by
  have small : ∀ u v, change u v ≤ 1 := by
    intro u v
    unfold change
    split <;> decide
  rw [step_eq _ _ ok]
  have ha := small (s .A) (t .A)
  have hb := small (s .B) (t .B)
  have hc := small (s .C) (t .C)
  unfold cost
  omega

def Valid (s : State) : List State → Prop
  | [] => True
  | t :: ts => legal s t ∧ Valid t ts

def count (s : State) : List State → Counts
  | [] => fun _ _ => 0
  | t :: ts => fun p i => events s t p i + count t ts p i

def budget (s : State) : List State → Nat
  | [] => 0
  | t :: ts => cost s t + budget t ts

theorem count_eq_budget (s : State) (ts : List State) (ok : Valid s ts) :
    sum12 (count s ts) = budget s ts := by
  induction ts generalizing s with
  | nil => rfl
  | cons t ts ih =>
    rw [Valid] at ok
    rw [budget, ← step_eq _ _ ok.1, ← ih _ ok.2]
    simp only [sum12, sum4, count]
    omega

def within (h : Nat) (m : Counts) : Prop := ∀ p i, m p i ≤ h

theorem total_le (h : Nat) (m : Counts) (bound : within h m) :
    sum12 m ≤ 12 * h := by
  have leg : ∀ p, sum4 (m p) ≤ 4 * h := by
    intro p
    have h₁ := bound p .S1
    have h₂ := bound p .S2
    have h₃ := bound p .S3
    have h₄ := bound p .S4
    unfold sum4
    omega
  have ha := leg .A
  have hb := leg .B
  have hc := leg .C
  unfold sum12
  omega

/-- At offset j, the latch is the j-th state including the initial one.
The list of transitions starts at command j (zero based). -/
def window (initial : State) (cmds : List State) (j n : Nat) : Counts :=
  count ((initial :: cmds)[j]?.getD initial) ((cmds.drop j).take n)

theorem sliding_II_implies_I (initial : State) (cmds : List State)
    (h : ∀ j, j+2000 ≤ cmds.length → within 148 (window initial cmds j 2000)) :
    ∀ j, j+2000 ≤ cmds.length →
      sum12 (window initial cmds j 2000) ≤ 1776 ∧
      sum12 (window initial cmds j 2000) ≤ 1777 := by
  intro j hj
  have t := total_le 148 _ (h j hj)
  omega

/-! Two explicit 2 000-step adjacent schedules, starting from (1,0,0).
They agree in aggregate turn-ons but differ sharply in device use. -/

def start : State
  | .A => .pos
  | _ => .zero

def neutral : State := fun _ => .zero
def down : State
  | .A => .zero
  | _ => .neg
def bottom : State
  | .A => .neg
  | _ => .zero
def up : State
  | .A => .zero
  | _ => .pos

def hold : Nat → List State
  | 0 => []
  | n+1 => start :: hold n

private theorem hold_spec (n : Nat) :
    (hold n).length = n ∧ Valid start (hold n) ∧
      ∀ p i, count start (hold n) p i = 0 := by
  induction n with
  | zero => exact ⟨rfl, trivial, fun _ _ => rfl⟩
  | succ n ih =>
    rw [hold, List.length_cons, ih.1, Valid]
    refine ⟨rfl, ⟨?_, ih.2.1⟩, ?_⟩
    · intro p
      cases p <;> trivial
    · intro p i
      simp only [count, ih.2.2]
      simp [events, rise]

def concentrated (pad : Nat) : Nat → List State
  | 0 => hold pad
  | n+1 => neutral :: start :: concentrated pad n

theorem concentrated_spec (pad n : Nat) :
    (concentrated pad n).length = pad + 2*n ∧
      Valid start (concentrated pad n) ∧
      ∀ p i, count start (concentrated pad n) p i =
        if p = .A ∧ (i = .S1 ∨ i = .S3) then n else 0 := by
  induction n with
  | zero => simpa [concentrated] using hold_spec pad
  | succ n ih =>
    rw [concentrated, List.length_cons, List.length_cons, ih.1, Valid, Valid]
    refine ⟨by omega, ⟨?_, ?_, ih.2.1⟩, ?_⟩
    · intro p
      cases p <;> trivial
    · intro p
      cases p <;> trivial
    · intro p i
      simp only [count, ih.2.2]
      cases p <;> cases i <;> simp [events, rise, gate, start, neutral, Nat.add_comm]

def balanced (pad : Nat) : Nat → List State
  | 0 => hold pad
  | n+1 => down :: bottom :: up :: start :: balanced pad n

theorem balanced_spec (pad n : Nat) :
    (balanced pad n).length = pad + 4*n ∧ Valid start (balanced pad n) ∧
      ∀ p i, count start (balanced pad n) p i = n := by
  induction n with
  | zero => simpa [balanced] using hold_spec pad
  | succ n ih =>
    rw [balanced, List.length_cons, List.length_cons, List.length_cons,
      List.length_cons, ih.1, Valid, Valid, Valid, Valid]
    refine ⟨by omega, ⟨?_, ?_, ?_, ?_, ih.2.1⟩, ?_⟩
    · intro p
      cases p <;> trivial
    · intro p
      cases p <;> trivial
    · intro p
      cases p <;> trivial
    · intro p
      cases p <;> trivial
    · intro p i
      simp only [count, ih.2.2]
      cases p <;> cases i <;> simp [events, rise, gate, start, down, bottom, up, Nat.add_comm]

/-- 1776 is attainable under the gate cap and the aggregate cannot
distinguish the two schedules. No grid voltage or MPC policy is assumed. -/
theorem same_total_opposite_device_test :
    ∃ a b : List State, a.length = 2000 ∧ b.length = 2000 ∧
      Valid start a ∧ Valid start b ∧ budget start a = 1776 ∧ budget start b = 1776 ∧
      within 148 (count start a) ∧ ¬ within 148 (count start b) := by
  obtain ⟨ha, hva, hga⟩ := balanced_spec 1408 148
  obtain ⟨hb, hvb, hgb⟩ := concentrated_spec 224 888
  refine ⟨balanced 1408 148, concentrated 224 888, ha, hb, hva, hvb, ?_, ?_, ?_, ?_⟩
  · rw [← count_eq_budget _ _ hva]
    simp only [sum12, sum4, hga]
  · rw [← count_eq_budget _ _ hvb]
    simp [sum12, sum4, hgb]
  · intro p i
    exact Nat.le_of_eq (hga p i)
  · intro hall
    have impossible := hall .A .S1
    rw [hgb] at impossible
    simp at impossible

/-- Change the second command only. Phase A now visits +1 instead of -1.
For that leg S1 and S3 each gain one, S2 and S4 each lose one. -/
def alternate (pad n : Nat) : List State :=
  down :: start :: up :: start :: balanced pad n

def extra (p : Phase) (i : Device) : Nat :=
  if p = .A then (if i = .S1 ∨ i = .S3 then 2 else 0) else 1

theorem alternate_spec (pad n : Nat) :
    (alternate pad n).length = pad + 4*n + 4 ∧ Valid start (alternate pad n) ∧
      ∀ p i, count start (alternate pad n) p i = n + extra p i := by
  obtain ⟨hl, hv, hc⟩ := balanced_spec pad n
  rw [alternate, List.length_cons, List.length_cons, List.length_cons,
    List.length_cons, hl, Valid, Valid, Valid, Valid]
  refine ⟨rfl, ⟨?_, ?_, ?_, ?_, hv⟩, ?_⟩
  · intro p
    cases p <;> trivial
  · intro p
    cases p <;> trivial
  · intro p
    cases p <;> trivial
  · intro p
    cases p <;> trivial
  · intro p i
    simp only [count, hc]
    cases p <;> cases i <;>
      simp [events, rise, gate, start, down, up, extra] <;> omega

/-- Both windows have 1 776 rises. One meets the cap and the other misses
by exactly one. The different command is a legal *alternative*, not a
direct transition across the two extreme levels. -/
theorem one_command_148_vs_149 :
    let a := balanced 1408 148
    let b := alternate 1408 147
    a.length = 2000 ∧ b.length = 2000 ∧
    Valid start a ∧ Valid start b ∧ budget start a = 1776 ∧ budget start b = 1776 ∧
    (∀ p i, count start a p i = 148) ∧
    within 149 (count start b) ∧ count start b .A .S1 = 149 ∧
    ¬ within 148 (count start b) := by
  obtain ⟨ha, hva, hga⟩ := balanced_spec 1408 148
  obtain ⟨hb, hvb, hgb⟩ := alternate_spec 1408 147
  refine ⟨ha, hb, hva, hvb, ?_, ?_, hga, ?_, hgb .A .S1, ?_⟩
  · rw [← count_eq_budget _ _ hva]
    simp only [sum12, sum4, hga]
  · rw [← count_eq_budget _ _ hvb]
    simp [sum12, sum4, hgb, extra]
  · intro p i
    rw [hgb]
    cases p <;> cases i <;> decide
  · intro hall
    have impossible := hall .A .S1
    rw [hgb] at impossible
    simp [extra] at impossible

end Npc.Hardware
