import Std

/-!
Paper 2, §6.2, equations (53) and (54).

All coefficients are integers after multiplying each comparison by a
positive denominator. The center and the common absolute radius are
(x/D, y/D) and r/D. D is any positive integer, unrelated to the capacitor
voltage limit. In particular r is not a number of decimal last-place units.
Each offset coordinate is independently bounded by r in this common scale.
The support multipliers are nonnegative integers, with their normalization
absorbed into the positive sum of weighted row norms.
-/
namespace Npc.Dual

structure Row where
  A : Int
  B : Int
  C : Int
  strict : Bool
  z : Nat

def mag (b : Int) := if 0 ≤ b then b else -b
def Row.H (u : Row) := mag u.B + mag u.C
def Row.gap (u : Row) (D x y : Int) := u.A * D + u.B * x + u.C * y
def Row.slack (u : Row) (D x y r : Int) := u.gap D x y - u.H * r
def Row.accepts (u : Row) (v : Int) : Prop := 0 ≤ v ∧ (u.strict = true → 0 < v)

def BoxOK (u : Row) (D x y r : Int) : Prop :=
  ∀ i j, -r ≤ i → i ≤ r → -r ≤ j → j ≤ r → u.accepts (u.gap D (x+i) (y+j))

private def offset (b r : Int) := if 0 ≤ b then -r else r

private theorem at_end (b r : Int) (hr : 0 ≤ r) :
    -r ≤ offset b r ∧ offset b r ≤ r ∧ b * offset b r = -(mag b * r) := by
  by_cases h : 0 ≤ b
  · simp only [offset, mag, if_pos h]
    exact ⟨Int.le_refl _, by omega, Int.mul_neg b r⟩
  · simp only [offset, mag, if_neg h, Int.neg_mul]
    omega

private theorem min_end (b r i : Int) (l : -r ≤ i) (h : i ≤ r) :
    -(mag b * r) ≤ b * i := by
  by_cases hz : 0 ≤ b
  · have hp := Int.mul_le_mul_of_nonneg_left l hz
    rw [Int.mul_neg] at hp
    simpa only [mag, if_pos hz] using hp
  · have hp := Int.mul_le_mul_of_nonneg_left h (show 0 ≤ -b by omega)
    rw [Int.neg_mul, Int.neg_mul] at hp
    simp only [mag, if_neg hz, Int.neg_mul]
    omega

/-- Per-row version of (53). This also handles zero slopes without division.
The minimum is at a corner, so no interior enumeration is needed. -/
theorem box_iff (u : Row) (D x y r : Int) (hr : 0 ≤ r) :
    BoxOK u D x y r ↔ u.accepts (u.slack D x y r) := by
  constructor
  · intro ok
    obtain ⟨p,q,e⟩ := at_end u.B r hr
    obtain ⟨s,t,f⟩ := at_end u.C r hr
    have z := ok _ _ p q s t
    have eq : u.slack D x y r = u.gap D (x+offset u.B r) (y+offset u.C r) := by
      unfold Row.slack Row.gap Row.H
      rw [Int.mul_add, Int.mul_add, Int.add_mul, e, f]
      omega
    exact eq.symm ▸ z
  · intro ok i j l₁ h₁ l₂ h₂
    have l := min_end u.B r i l₁ h₁
    have m := min_end u.C r j l₂ h₂
    have ge : u.slack D x y r ≤ u.gap D (x+i) (y+j) := by
      unfold Row.slack Row.gap Row.H
      rw [Int.mul_add, Int.mul_add, Int.add_mul]
      omega
    exact ⟨Int.le_trans ok.1 ge, fun ht => Int.lt_of_lt_of_le (ok.2 ht) ge⟩

def Feasible (rows : List Row) (D x y r : Int) : Prop :=
  0 < D ∧ 0 ≤ r ∧ ∀ u ∈ rows, BoxOK u D x y r

/-- All row bounds of (53), with the correct endpoint convention. Strict
rows have a one-unit minimum margin in the common integer scale. -/
theorem radius_iff (rows : List Row) (D x y r : Int) :
    Feasible rows D x y r ↔ 0 < D ∧ 0 ≤ r ∧ ∀ u ∈ rows,
      u.H * r + (if u.strict then 1 else 0) ≤ u.gap D x y := by
  constructor
  · rintro ⟨hd,hr,ok⟩
    refine ⟨hd,hr,?_⟩
    intro u hu
    have hm := (box_iff u D x y r hr).mp (ok u hu)
    unfold Row.accepts Row.slack at hm
    cases e : u.strict <;> simp [e] at hm ⊢ <;> omega
  · rintro ⟨hd,hr,ok⟩
    refine ⟨hd,hr,?_⟩
    intro u hu
    apply (box_iff u D x y r hr).mpr
    have hm := ok u hu
    unfold Row.accepts Row.slack
    cases e : u.strict <;> simp [e] at hm ⊢ <;> omega

def dot (f : Row → Int) : List Row → Int
  | [] => 0
  | u :: us => (u.z : Int) * f u + dot f us

def Certificate (rows : List Row) : Prop :=
  dot Row.B rows = 0 ∧ dot Row.C rows = 0 ∧ 0 < dot Row.H rows

def PositiveStrict (rows : List Row) : Prop :=
  ∃ u ∈ rows, 0 < u.z ∧ u.strict = true

private theorem dot_identity (rows : List Row) (D x y r : Int) :
    dot (fun u => u.slack D x y r) rows =
      dot Row.A rows * D + dot Row.B rows * x + dot Row.C rows * y - dot Row.H rows * r := by
  induction rows with
  | nil => simp [dot]
  | cons u rows ih =>
    simp only [dot, ih]
    simp only [Row.slack, Row.gap, Int.mul_sub, Int.mul_add, Int.add_mul,
      ← Int.mul_assoc]
    omega

private theorem dot_positive (rows : List Row) (f : Row → Int)
    (ok : ∀ u ∈ rows, u.accepts (f u)) :
    0 ≤ dot f rows ∧ (PositiveStrict rows → 0 < dot f rows) := by
  induction rows with
  | nil => simp [dot, PositiveStrict]
  | cons u rows ih =>
    have ou := ok u (by simp)
    have rest := ih (fun v h => ok v (by simp [h]))
    have nonneg := Int.mul_nonneg (show (0 : Int) ≤ (u.z : Int) by omega) ou.1
    rw [dot]
    have nr := rest.1
    refine ⟨by omega, ?_⟩
    rintro ⟨v, hv, hz, hs⟩
    rcases List.mem_cons.mp hv with rfl | hv
    · have pos := Int.mul_pos (show (0 : Int) < (v.z : Int) by omega) (ou.2 hs)
      omega
    · have pos := rest.2 ⟨v, hv, hz, hs⟩
      omega

/-- Proposition 6. This is the cross-multiplied weak dual bound
r/D ≤ (Σ z A)/(Σ z H). If a strict row carries positive weight,
even equality is impossible. No strong duality assertion is needed. -/
theorem multiplier_bound {rows : List Row} {D x y r : Int}
    (cert : Certificate rows) (ok : Feasible rows D x y r) :
    dot Row.H rows * r ≤ dot Row.A rows * D ∧
    (PositiveStrict rows → dot Row.H rows * r < dot Row.A rows * D) := by
  have z := dot_positive rows (fun u => u.slack D x y r)
    (fun u hu => (box_iff u D x y r ok.2.1).mp (ok.2.2 u hu))
  rw [dot_identity, cert.1, cert.2.1, Int.zero_mul, Int.zero_mul] at z
  refine ⟨by omega, fun hs => ?_⟩
  have sp := z.2 hs
  omega

/-! Numerical specialization to Table 11. Each of the three recorded
rational margins is multiplied by 2^62. Strictness in row 1 follows from
the command IDs 9 < 18. Rows 2 and 3 compare 25 vs 15 and 14 vs 2.
These numbers are data, not a verified extraction from MATLAB. -/
def support : List Row := [
  ⟨-8948224135843813, 3874494637115408, 768614336404564608, true, 5124879198815210⟩,
  ⟨-2243721444462971, -9870568403494052, 1537228672809129216, false, 15057118078317263⟩,
  ⟨4523216068996632, 7308128804086447, -1537228672809129216, false, 17619557677724868⟩]

theorem support_cert : Certificate support := by
  unfold Certificate
  decide +kernel

theorem support_strict : PositiveStrict support := by
  exact ⟨⟨-8948224135843813,3874494637115408,768614336404564608,true,5124879198815210⟩,
    List.mem_cons.mpr (Or.inl rfl), by decide, rfl⟩

/-- Strict upper bound for any rational box meeting the three comparisons,
in the original physical weights, not in millionths of a weight. -/
theorem support_upper {D x y r : Int} (ok : Feasible support D x y r) :
    54467823156728838323875337795926328 * r <
      54519952244414967437712280473 * D := by
  have h := (multiplier_bound support_cert ok).2 support_strict
  rw [show dot Row.H support = 54467823156728838323875337795926328 by decide +kernel,
      show dot Row.A support = 54519952244414967437712280473 by decide +kernel] at h
  exact h

/-- Inclusion uses score coefficients and tie direction only. A row's
multiplier is a proof weight and need not be stored in the original table. -/
def Includes (small big : List Row) : Prop :=
  ∀ u ∈ small, ∃ z : Nat, {u with z := z} ∈ big

theorem support_upper_full {rows : List Row} {D x y r : Int}
    (inc : Includes support rows) (ok : Feasible rows D x y r) :
    54467823156728838323875337795926328 * r <
      54519952244414967437712280473 * D := by
  apply support_upper (x := x) (y := y)
  refine ⟨ok.1, ok.2.1, ?_⟩
  intro u hu
  obtain ⟨z, hz⟩ := inc u hu
  exact ok.2.2 {u with z := z} hz

/-- At any weakly feasible rational contact, shrinking the radius by
1/(D*n) clears all positive-slope strict constraints. Zero-slope strict
rows must already have positive margins. -/
theorem inward {rows : List Row} {D x y r n : Int} (hd : 0 < D) (hr : 0 < r)
    (hn : 0 < n)
    (weak : ∀ u ∈ rows, 0 ≤ u.slack D x y r ∧
      (u.strict = true → 0 < u.H ∨ 0 < u.slack D x y r)) :
    Feasible rows (D*n) (x*n) (y*n) (r*n-1) := by
  have pos := Int.mul_pos hr hn
  refine ⟨Int.mul_pos hd hn, by omega, ?_⟩
  intro u hu
  apply (box_iff _ _ _ _ _ (by omega)).mpr
  have scale : u.slack (D*n) (x*n) (y*n) (r*n-1) = u.slack D x y r * n + u.H := by
    simp only [Row.slack, Row.gap, Int.mul_sub, Int.mul_one, Int.sub_mul, Int.add_mul,
      ← Int.mul_assoc]
    omega
  rw [scale]
  have norm : 0 ≤ u.H := by
    unfold Row.H mag
    split <;> split <;> omega
  have z := weak u hu
  have nz := Int.mul_nonneg z.1 (Int.le_of_lt hn)
  refine ⟨by omega, ?_⟩
  intro strict
  rcases z.2 strict with a | b
  · omega
  · have lt := Int.mul_pos b hn
    omega

def d0 : Int := 5233093718876289190546515093198202647114340860524928
def x0 : Int := 4648934827310860525570779737591738008979378499051984
def y0 : Int := 37494316036120416161973458095725787980793705365395
def r0 : Int := 5238102114393695376692413413196436761793162448

theorem support_contact (u : Row) (hu : u ∈ support) :
    u.slack d0 x0 y0 r0 = 0 ∧ 0 < u.H := by
  simp only [support, List.mem_cons, List.not_mem_nil, or_false] at hu
  rcases hu with e | e | e <;> subst u <;> decide +kernel

/-- The radius at the tabulated center approaches the bound from below
for these three rows. The equality gives exactly one common-denominator
unit of slack in the radius. This is not a check of all 333267 margins. -/
theorem support_approach (n : Int) (hn : 0 < n) :
    Feasible support (d0*n) (x0*n) (y0*n) (r0*n-1) ∧
    54467823156728838323875337795926328 * ((r0*n-1)+1) =
      54519952244414967437712280473 * (d0*n) := by
  constructor
  · apply inward (by decide +kernel) (by decide +kernel) hn
    intro u hu
    obtain ⟨ez, hp⟩ := support_contact u hu
    exact ⟨by omega, fun _ => Or.inl hp⟩
  · rw [Int.sub_add_cancel, ← Int.mul_assoc, ← Int.mul_assoc]
    exact congrArg (fun z : Int => z*n) (show
      54467823156728838323875337795926328 * r0 =
      54519952244414967437712280473 * d0 by decide +kernel)

end Npc.Dual
