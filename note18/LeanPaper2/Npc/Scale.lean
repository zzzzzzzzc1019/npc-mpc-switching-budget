import Std

/-!
Common denominators for the unrounded plant in Table 1.

Q is an unreduced rational with positive denominator. Denotes uses exact
cross-multiplication. All denominators below are sufficient, not minimal.
Only the true plant is propagated here. The command stream is arbitrary, so
it can include the initial latch and the output of any predictor. No statement
about the correctness of an external decision stream is assumed or concluded.
-/
namespace Npc.Scale

structure Q where
  num : Int
  den : Nat
  pos : 0 < den

namespace Q

def add (x y : Q) : Q :=
  ⟨x.num * ↑y.den + y.num * ↑x.den, x.den * y.den, Nat.mul_pos x.pos y.pos⟩

def scale (a : Int) (x : Q) : Q := ⟨a * x.num, x.den, x.pos⟩

def divN (x : Q) (b : Nat) (hb : 0 < b) : Q :=
  ⟨x.num, x.den * b, Nat.mul_pos x.pos hb⟩

def square (x : Q) : Q :=
  ⟨x.num * x.num, x.den * x.den, Nat.mul_pos x.pos x.pos⟩

def constant (i : Int) : Q := ⟨i, 1, by decide⟩

def ref (i : Int) : Q := ⟨i, 100000000, by decide⟩

/-- x is equal to z divided by d, when d is positive. -/
def Denotes (x : Q) (d : Nat) (z : Int) : Prop :=
  x.num * (d : Int) = z * (x.den : Int)

def HasDen (x : Q) (d : Nat) : Prop := ∃ z : Int, x.Denotes d z
def NatDen (x : Q) (d : Nat) : Prop := ∃ z : Nat, x.Denotes d z

variable {x y : Q} {d e : Nat} {a b : Int}

theorem Denotes.enlarge (h : x.Denotes d a) (e : Nat) :
    x.Denotes (d * e) (a * e) := by
  unfold Denotes at *
  rw [Int.natCast_mul, ← Int.mul_assoc, h]
  ac_rfl

theorem Denotes.plus (hx : x.Denotes d a) (hy : y.Denotes d b) :
    (x.add y).Denotes d (a + b) := by
  unfold Denotes at *
  simp only [add, Int.natCast_mul, Int.add_mul]
  rw [Int.mul_right_comm x.num, Int.mul_right_comm y.num, hx, hy]
  congr 1 <;> ac_rfl

theorem HasDen.enlarge (h : x.HasDen d) (e : Nat) : x.HasDen (d * e) := by
  obtain ⟨a, ha⟩ := h
  exact ⟨_, ha.enlarge e⟩

theorem HasDen.plus (hx : x.HasDen d) (hy : y.HasDen d) : (x.add y).HasDen d := by
  obtain ⟨a, ha⟩ := hx
  obtain ⟨b, hb⟩ := hy
  exact ⟨_, ha.plus hb⟩

theorem HasDen.times (h : x.HasDen d) (k : Int) : (x.scale k).HasDen d := by
  obtain ⟨a, ha⟩ := h
  refine ⟨k * a, ?_⟩
  unfold Denotes at *
  simp only [scale, Int.mul_assoc, ha]

theorem HasDen.divide (h : x.HasDen d) (e : Nat) (he : 0 < e) :
    (x.divN e he).HasDen (d * e) := by
  obtain ⟨a, ha⟩ := h
  refine ⟨a, ?_⟩
  unfold Denotes at *
  simp only [divN, Int.natCast_mul, ← Int.mul_assoc, ha]

theorem HasDen.squared (h : x.HasDen d) : x.square.NatDen (d * d) := by
  obtain ⟨a, ha⟩ := h
  refine ⟨a.natAbs * a.natAbs, ?_⟩
  unfold Denotes at *
  simp only [square, Int.natCast_mul]
  calc
    _ = (x.num * (d : Int)) * (x.num * (d : Int)) := by ac_rfl
    _ = (a * a) * ((x.den : Int) * x.den) := by rw [ha]; ac_rfl
    _ = _ := by rw [← Int.natCast_mul a.natAbs a.natAbs, Int.natAbs_mul_self]

theorem NatDen.plus (hx : x.NatDen d) (hy : y.NatDen d) : (x.add y).NatDen d := by
  obtain ⟨a, ha⟩ := hx
  obtain ⟨b, hb⟩ := hy
  refine ⟨a+b, ?_⟩
  rw [Int.natCast_add]
  exact ha.plus hb

theorem NatDen.enlarge (h : x.NatDen d) (e : Nat) : x.NatDen (d * e) := by
  obtain ⟨a, ha⟩ := h
  refine ⟨a*e, ?_⟩
  rw [Int.natCast_mul]
  exact ha.enlarge e

theorem constant_den (i : Int) (d : Nat) : (constant i).HasDen d :=
  ⟨i * d, by simp [Denotes, constant]⟩

/-- Cross-multiplication order on positive-denominator fractions. -/
def Le (x y : Q) : Prop := x.num * ↑y.den ≤ y.num * ↑x.den

private theorem times_iff {z : Int} (hz : 0 < z) (a b : Int) :
    a ≤ b ↔ a * z ≤ b * z := by
  constructor
  · intro h
    exact Int.mul_le_mul_of_nonneg_right h (by omega)
  · intro h
    by_cases k : a ≤ b
    · exact k
    · have t := Int.mul_lt_mul_of_pos_right (show b < a by omega) hz
      omega

theorem Denotes.le_iff (hx : x.Denotes d a) (hy : y.Denotes d b)
    (hd : 0 < d) : x.Le y ↔ a ≤ b := by
  have hd' : 0 < (d : Int) := Int.ofNat_pos.mpr hd
  have hp : 0 < (x.den : Int) * (y.den : Int) :=
    Int.mul_pos (Int.ofNat_pos.mpr x.pos) (Int.ofNat_pos.mpr y.pos)
  unfold Denotes at hx hy
  have left : x.num * ↑y.den * ↑d = a * ((x.den : Int) * y.den) := by
    rw [Int.mul_right_comm x.num, hx, Int.mul_assoc]
  have right : y.num * ↑x.den * ↑d = b * ((x.den : Int) * y.den) := by
    rw [Int.mul_right_comm y.num, hy]
    ac_rfl
  unfold Le
  rw [times_iff hd', left, right, ← times_iff hp]

theorem Denotes.unique (hx : x.Denotes d a) (hy : x.Denotes d b) : a = b := by
  have pos := Int.ofNat_pos.mpr x.pos
  exact Int.eq_of_mul_eq_mul_right (by omega : (x.den : Int) ≠ 0) (hx.symm.trans hy)

noncomputable def NatDen.code (h : x.NatDen d) : Nat := Classical.choose h

theorem NatDen.represents (h : x.NatDen d) : x.Denotes d h.code :=
  Classical.choose_spec h

theorem NatDen.unique (h : x.NatDen d) {m : Nat} (hm : x.Denotes d m) :
    h.code = m := by
  have e := h.represents.unique hm
  omega

theorem NatDen.le_iff (hx : x.NatDen d) (hy : y.NatDen d) (hd : 0 < d) :
    x.Le y ↔ hx.code ≤ hy.code :=
  (hx.represents.le_iff hy.represents hd).trans Int.ofNat_le

theorem NatDen.strict_iff (hx : x.NatDen d) (hy : y.NatDen d) (hd : 0 < d) :
    ¬ y.Le x ↔ hx.code < hy.code := by
  rw [hy.le_iff hx hd]
  omega

end Q

inductive Plant where
  | low | nominal | high

def Plant.h : Plant → Nat
  | .low => 7
  | .nominal => 10
  | .high => 13

def Plant.divisor (s : Plant) : Nat := 4134 * s.h

theorem Plant.divisor_pos (s : Plant) : 0 < s.divisor := by cases s <;> decide

def factor : Nat := 44 * 4134 * 7 * 10 * 13
def D (n : Nat) : Nat := 100000000 * factor ^ n

theorem positive_D (n : Nat) : 0 < D n :=
  Nat.mul_pos (by decide) (Nat.pow_pos (by decide : 0 < factor))

theorem step_D (n : Nat) : D (n + 1) = D n * factor := by
  unfold D
  rw [Nat.pow_succ, Nat.mul_assoc]

theorem divisible_current (s : Plant) : s.divisor ∣ factor := by cases s <;> decide
theorem divisible_voltage : 44 ∣ factor := by decide

theorem ref_den (r : Int) (n : Nat) : (Q.ref r).HasDen (D n) := by
  have h : (Q.ref r).HasDen 100000000 := ⟨r, rfl⟩
  exact h.enlarge _

theorem lift_den {x : Q} {n t : Nat} (hx : x.HasDen (D n)) (hn : n ≤ t) :
    x.HasDen (D t) := by
  have h : D t = D n * factor ^ (t-n) := by
    unfold D
    rw [Nat.mul_assoc, ← Nat.pow_add, Nat.add_sub_of_le hn]
  rw [h]
  exact hx.enlarge _

theorem divide_step {x : Q} {n b : Nat} (hx : x.HasDen (D n))
    (hb : 0 < b) (hd : b ∣ factor) : (x.divN b hb).HasDen (D (n+1)) := by
  obtain ⟨k, hk⟩ := hd
  rw [step_D, hk, ← Nat.mul_assoc]
  exact (hx.divide b hb).enlarge k

abbrev Phase := Fin 3
abbrev Command := Phase → Fin 3
abbrev Reference := Nat → Phase → Int

def level (a : Command) (j : Phase) : Int := (a j).val - (1 : Int)
def magnitude (a : Command) (j : Phase) : Int := (level a j).natAbs
def total (f : Phase → Int) : Int := f 0 + f 1 + f 2

structure State where
  i : Phase → Q
  d : Q

def State.AtScale (x : State) (n : Nat) : Prop :=
  (∀ j, (x.i j).HasDen (D n)) ∧ x.d.HasDen (D n)

def start (r : Reference) : State :=
  ⟨fun j => Q.ref (r 0 j), Q.constant 0⟩

/-- Exact numerator in advance, before dividing by 4134 h. The current and
    voltage terms are evaluated at the same previous state. -/
def currentNumerator (s : Plant) (i d : Q) (r b c : Int) : Q :=
  ((i.scale (↑s.divisor - 3)).add ((Q.ref r).scale 3000)).add
    ((Q.constant b).add (d.scale c))

def currentStep (s : Plant) (x : State) (r : Phase → Int)
    (a : Command) (j : Phase) : Q :=
  let b := 90000 * (total (level a) - 3 * level a j)
  let c := 5 * (total (magnitude a) - 3 * magnitude a j)
  (currentNumerator s (x.i j) x.d (r j) b c).divN s.divisor s.divisor_pos

def neutralTerm (x : State) (a : Command) (j : Phase) : Q :=
  if (a j).val = 1 then x.i j else Q.constant 0

def injection (x : State) (a : Command) : Q :=
  if (a 0).val = 1 ∧ (a 1).val = 1 ∧ (a 2).val = 1 then Q.constant 0
  else ((neutralTerm x a 0).add (neutralTerm x a 1)).add (neutralTerm x a 2)

def advance (s : Plant) (x : State) (r : Phase → Int) (a : Command) : State :=
  ⟨currentStep s x r a,
   x.d.add (((injection x a).scale (-1)).divN 44 (by decide))⟩

theorem advance_den (s : Plant) {x : State} {n : Nat} (hx : x.AtScale n)
    (r : Phase → Int) (a : Command) :
    (advance s x r a).AtScale (n+1) := by
  constructor
  · intro j
    unfold advance
    simp only [currentStep]
    apply divide_step _ _ (divisible_current s)
    unfold currentNumerator
    exact (((hx.1 j).times _).plus ((ref_den _ n).times _)).plus
      ((Q.constant_den _ _).plus (hx.2.times _))
  · have hi (j : Phase) : (neutralTerm x a j).HasDen (D n) := by
      unfold neutralTerm
      split
      · exact hx.1 j
      · exact Q.constant_den _ _
    have hs : (injection x a).HasDen (D n) := by
      unfold injection
      split
      · exact Q.constant_den _ _
      · exact ((hi 0).plus (hi 1)).plus (hi 2)
    exact (lift_den hx.2 (Nat.le_succ _)).plus
      (divide_step (hs.times (-1)) (by decide) divisible_voltage)

/-- The stream is indexed by actual application time, including the latch at 0. -/
def trace (s : Plant) (r : Reference) (a : Nat → Command) : Nat → State
  | 0 => start r
  | n+1 => advance s (trace s r a n) (r n) (a n)

theorem trace_den (s : Plant) (r : Reference) (a : Nat → Command) (n : Nat) :
    (trace s r a n).AtScale n := by
  induction n with
  | zero => exact ⟨fun j => ref_den _ 0, Q.constant_den _ _⟩
  | succ n ih => exact advance_den s ih _ _

def phaseLoss (x : State) (r : Phase → Int) (j : Phase) : Q :=
  ((x.i j).add ((Q.ref (r j)).scale (-1))).square

def loss (x : State) (r : Phase → Int) : Q :=
  ((phaseLoss x r 0).add (phaseLoss x r 1)).add (phaseLoss x r 2)

theorem loss_den (s : Plant) (r : Reference) (a : Nat → Command)
    {n t : Nat} (hn : n ≤ t) :
    (loss (trace s r a n) (r n)).NatDen (D t * D t) := by
  have hp (j : Phase) :
      (phaseLoss (trace s r a n) (r n) j).NatDen (D t * D t) :=
    ((lift_den ((trace_den s r a n).1 j) hn).plus
      ((ref_den _ t).times (-1))).squared
  exact ((hp 0).plus (hp 1)).plus (hp 2)

def energy (s : Plant) (r : Reference) (a : Nat → Command)
    (first : Nat) : Nat → Q
  | 0 => Q.constant 0
  | n+1 => (energy s r a first n).add (loss (trace s r a (first+n)) (r (first+n)))

theorem energy_den (s : Plant) (r : Reference) (a : Nat → Command)
    (first count t : Nat) (ht : first + count ≤ t) :
    (energy s r a first count).NatDen (D t * D t) := by
  induction count with
  | zero =>
    rw [energy]
    exact ⟨0, by simp [Q.Denotes, Q.constant]⟩
  | succ n ih =>
    rw [energy]
    exact (ih (by omega)).plus (loss_den s r a (by omega))

/-- Equation (5a) uses states 2002 through 4001 inclusive. The common
    denominator is shared by all three plants, all commands and all reference
    rows on the prescribed grid. This is a symbolic existence result. -/
theorem energy_scaled (s : Plant) (r : Reference) (a : Nat → Command) :
    (energy s r a 2002 2000).NatDen ((D 4002 * D 4002) * 10^54) :=
  (energy_den s r a 2002 2000 4002 (by decide)).enlarge _

theorem energy_scale_pos : 0 < (D 4002 * D 4002) * 10^54 :=
  Nat.mul_pos (Nat.mul_pos (positive_D _) (positive_D _)) (Nat.pow_pos (by decide))

/-- Comparing the scaled integer numerators preserves all weak comparisons
    and hence ties, even for two different plants and command streams. -/
theorem energy_order (s t : Plant) (r u : Reference) (a b : Nat → Command) :
    (energy s r a 2002 2000).Le (energy t u b 2002 2000) ↔
      (energy_scaled s r a).code ≤ (energy_scaled t u b).code :=
  (energy_scaled s r a).le_iff (energy_scaled t u b) energy_scale_pos

end Npc.Scale
