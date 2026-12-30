import Std

/-! Paper 2, Theorem 2 and (36)–(37).

The coordinates are signed integers, so offsets at zero cannot silently
saturate. A code outside the two nonnegative axes must be rejected by the
input predicate. A single offset is fixed for the entire command history.
The counting theorem assumes a complete finite description of the vertical
intersection by separated integer runs. It constructs a duplicate-free list
with exactly the claimed membership predicate and length.
-/

namespace Npc.Quant

abbrev Region := Int → Int → Prop

def Erode (W : Region) (a b : Nat) (x y : Int) : Prop :=
  ∀ u v : Int, x - a ≤ u → u ≤ x + a → y - b ≤ v → v ≤ y + b → W u v

theorem erode_iff_offsets (W : Region) (a b : Nat) (x y : Int) :
    Erode W a b x y ↔
      ∀ i j : Int, -(a : Int) ≤ i → i ≤ a → -(b : Int) ≤ j → j ≤ b →
        W (x + i) (y + j) := by
  constructor
  · intro h i j hi hi' hj hj'
    exact h (x + i) (y + j) (by omega) (by omega) (by omega) (by omega)
  · intro h u v hu hu' hv hv'
    have z := h (u - x) (v - y) (by omega) (by omega) (by omega) (by omega)
    rw [show x + (u - x) = u by omega, show y + (v - y) = v by omega] at z
    exact z

variable {Γ : Type}

def KeepValue (F : Γ → Region) (a b : Nat) (x y : Int) : Prop :=
  Erode (fun u v => ∃ g, F g u v) a b x y

def KeepCmd (F : Γ → Region) (a b : Nat) (x y : Int) : Prop :=
  ∃ g, Erode (F g) a b x y

theorem command_implies_value (F : Γ → Region) (a b : Nat) (x y : Int) :
    KeepCmd F a b x y → KeepValue F a b x y := by
  rintro ⟨g, hg⟩ u v hu hu' hv hv'
  exact ⟨g, hg u v hu hu' hv hv'⟩

/-- A three-code example where requiring a common history loses a center. -/
theorem value_does_not_imply_command :
    ∃ F : Int → Region, KeepValue F 1 0 2 0 ∧ ¬ KeepCmd F 1 0 2 0 := by
  refine ⟨fun g x y => x = g ∧ y = 0 ∧ 1 ≤ g ∧ g ≤ 3, ?_, ?_⟩
  · intro u v hu hu' hv hv'
    exact ⟨u, rfl, by omega, by omega, by omega⟩
  · rintro ⟨g, hg⟩
    have e₁ : (1 : Int) = g := (hg 1 0 (by decide) (by decide) (by decide) (by decide)).1
    have e₃ : (3 : Int) = g := (hg 3 0 (by decide) (by decide) (by decide) (by decide)).1
    omega

/-! After clearing positive denominators, a score margin is integer-valued.
A strict comparison against a higher-priority rival requires margin ≥ 1. -/
structure Row where
  A : Int
  B : Int
  C : Int
  strict : Bool

def Row.ok (r : Row) (x y : Int) : Prop :=
  (if r.strict then (1 : Int) else 0) ≤ r.A + r.B * x + r.C * y

theorem strict_iff (A B C x y : Int) :
    (Row.mk A B C true).ok x y ↔ 0 < A + B * x + C * y := by
  change (1 : Int) ≤ A + B*x + C*y ↔ _
  omega

def Cell (rows : List Row) : Region :=
  fun x y => ∀ r ∈ rows, r.ok x y

def Ends (l h t : Int) : Prop := t = l ∨ t = h

def Corners (W : Region) (a b : Nat) (x y : Int) : Prop :=
  ∀ u v : Int, Ends (x-a) (x+a) u → Ends (y-b) (y+b) v → W u v

private theorem endpointMin (m l h t : Int) (hl : l ≤ t) (hh : t ≤ h) :
    ∃ z, Ends l h z ∧ m * z ≤ m * t := by
  by_cases hz : 0 ≤ m
  · exact ⟨l, Or.inl rfl, Int.mul_le_mul_of_nonneg_left hl hz⟩
  · have neg : 0 ≤ -m := by omega
    have q := Int.mul_le_mul_of_nonneg_left hh neg
    rw [Int.neg_mul, Int.neg_mul] at q
    exact ⟨h, Or.inr rfl, by omega⟩

/-- Equation (41) permits mixed strict and non-strict decision comparisons.
The worst endpoint may differ for every row. -/
theorem cell_iff_corners (rows : List Row) (a b : Nat) (x y : Int) :
    Erode (Cell rows) a b x y ↔ Corners (Cell rows) a b x y := by
  constructor
  · intro hc u v hu hv
    unfold Ends at hu hv
    exact hc u v (by omega) (by omega) (by omega) (by omega)
  · intro hc u v hu hu' hv hv' r hr
    obtain ⟨s, hs, hs'⟩ := endpointMin r.B _ _ _ hu hu'
    obtain ⟨t, ht, ht'⟩ := endpointMin r.C _ _ _ hv hv'
    have hy := hc s t hs ht r hr
    unfold Row.ok at *
    omega

theorem command_iff_common_corners (rows : Γ → List Row) (a b : Nat) (x y : Int) :
    KeepCmd (fun g => Cell (rows g)) a b x y ↔
      ∃ g, Corners (Cell (rows g)) a b x y := by
  constructor
  · rintro ⟨g, hg⟩
    exact ⟨g, (cell_iff_corners _ _ _ _ _).mp hg⟩
  · rintro ⟨g, hg⟩
    exact ⟨g, (cell_iff_corners _ _ _ _ _).mpr hg⟩

/-- Omitting the shared history invalidates the four-corner test. The two
integer half-planes here are x < 2 and x ≥ 3. The middle column is absent.
This is a geometric example, without a claim of NPC realizability. -/
theorem corners_fail_for_union :
    ∃ R S : List Row, let W := fun x y => Cell R x y ∨ Cell S x y
      Corners W 1 1 2 2 ∧ ¬ Erode W 1 1 2 2 := by
  refine ⟨[⟨2,-1,0,true⟩], [⟨-3,1,0,false⟩], ?_, ?_⟩
  · intro u v hu _
    rcases hu with rfl | rfl <;> simp [Cell, Row.ok]
  · intro h
    have bad := h 2 2 (by decide) (by decide) (by decide) (by decide)
    simp [Cell, Row.ok] at bad

/-! Vertical intersection, followed by horizontal erosion. -/
def Vert (W : Region) (b : Nat) (y x : Int) : Prop :=
  ∀ v : Int, y - b ≤ v → v ≤ y + b → W x v

def Across (P : Int → Prop) (a : Nat) (x : Int) : Prop :=
  ∀ u : Int, x - a ≤ u → u ≤ x + a → P u

theorem erode_iff_across (W : Region) (a b : Nat) (x y : Int) :
    Erode W a b x y ↔ Across (Vert W b y) a x := by
  constructor
  · exact fun h u hu hu' v hv hv' => h u v hu hu' hv hv'
  · exact fun h u v hu hu' hv hv' => h u hu hu' v hv hv'

structure Run where
  lo : Int
  n : Nat

def Run.hi (r : Run) : Int := r.lo + r.n
def Run.inside (r : Run) (x : Int) : Prop := r.lo ≤ x ∧ x < r.hi

def Hit : List Run → Int → Prop
  | [], _ => False
  | r :: rs, x => r.inside x ∨ Hit rs x

/-- Half-open runs. The first excluded code must be a genuine hole.
Adjacent intervals must be joined before this theorem is applied. -/
def Gaps : List Run → Prop
  | [] => True
  | r :: rs => (∀ x, Hit rs x → r.hi < x) ∧ Gaps rs

def points (l : Int) : Nat → List Int
  | 0 => []
  | n+1 => l :: points (l+1) n

theorem mem_points (x l : Int) (n : Nat) :
    x ∈ points l n ↔ l ≤ x ∧ x < l+n := by
  induction n generalizing l with
  | zero => simp [points]
  | succ n ih =>
    rw [points, List.mem_cons, ih]
    omega

theorem points_nodup (l : Int) (n : Nat) : (points l n).Nodup := by
  induction n generalizing l with
  | zero => simp [points]
  | succ n ih =>
    rw [points, List.nodup_cons, mem_points]
    exact ⟨by omega, ih _⟩

theorem points_length (l : Int) (n : Nat) : (points l n).length = n := by
  induction n generalizing l with
  | zero => rfl
  | succ n ih => simp [points, ih]

def shrunk (r : Run) (a : Nat) : List Int :=
  points (r.lo + a) (r.n - 2*a)

theorem mem_shrunk (r : Run) (a : Nat) (x : Int) :
    x ∈ shrunk r a ↔ r.lo ≤ x-a ∧ x+a < r.hi := by
  rw [shrunk, mem_points, Run.hi]
  omega

def centers (a : Nat) : List Run → List Int
  | [] => []
  | r :: rs => shrunk r a ++ centers a rs

theorem mem_centers (a : Nat) (rs : List Run) (x : Int) (h : Gaps rs) :
    x ∈ centers a rs ↔ Across (Hit rs) a x := by
  induction rs with
  | nil =>
    constructor
    · simp [centers]
    · intro y
      exact False.elim (y x (by omega) (by omega))
  | cons r rs ih =>
    obtain ⟨gap, ht⟩ := (show (∀ u, Hit rs u → r.hi < u) ∧ Gaps rs from h)
    rw [centers, List.mem_append, mem_shrunk, ih ht]
    constructor
    · intro hc u hu hu'
      cases hc with
      | inl hx => exact Or.inl (show r.inside u from ⟨by omega, by omega⟩)
      | inr hx => exact Or.inr (hx u hu hu')
    · intro hw
      have start : r.inside (x-a) ∨ Hit rs (x-a) := hw (x-a) (by omega) (by omega)
      cases start with
      | inl h0 =>
        unfold Run.inside at h0
        left
        refine ⟨h0.1, ?_⟩
        by_cases hr : x+a < r.hi
        · exact hr
        · have hole : r.inside r.hi ∨ Hit rs r.hi := hw r.hi (by omega) (by omega)
          cases hole with
          | inl hi => have z := hi.2; omega
          | inr hi => have z := gap _ hi; omega
      | inr h0 =>
        have rightOf := gap _ h0
        right
        intro u hu hu'
        have hu0 : r.inside u ∨ Hit rs u := hw u hu hu'
        exact hu0.resolve_left (by unfold Run.inside; omega)

private theorem join_nodup {α : Type} (xs ys : List α)
    (hx : xs.Nodup) (hy : ys.Nodup) (sep : ∀ z, z ∈ xs → z ∈ ys → False) :
    (xs ++ ys).Nodup := by
  induction xs with
  | nil => exact hy
  | cons x xs ih =>
    rw [List.nodup_cons] at hx
    rw [List.cons_append, List.nodup_cons, List.mem_append]
    exact ⟨fun hz => hz.elim hx.1 (sep x (by simp)),
      ih hx.2 (fun z hz => sep z (List.mem_cons.mpr (Or.inr hz)))⟩

theorem centers_nodup (a : Nat) (rs : List Run) (h : Gaps rs) :
    (centers a rs).Nodup := by
  induction rs with
  | nil => simp [centers]
  | cons r rs ih =>
    obtain ⟨gap, ht⟩ := (show (∀ u, Hit rs u → r.hi < u) ∧ Gaps rs from h)
    rw [centers]
    apply join_nodup _ _ (points_nodup _ _) (ih ht)
    intro x first rest
    have leftOf := (mem_shrunk r a x).mp first
    have rightOf := gap x ((mem_centers a rs x ht).mp rest x (by omega) (by omega))
    omega

theorem centers_length (a : Nat) (rs : List Run) :
    (centers a rs).length = (rs.map (fun r => r.n - 2*a)).sum := by
  induction rs with
  | nil => rfl
  | cons r rs ih => simp [centers, shrunk, points_length, ih]

structure Line where
  y : Int
  runs : List Run

def Well : List Line → Prop
  | [] => True
  | l :: ls => Gaps l.runs ∧ (∀ t ∈ ls, l.y ≠ t.y) ∧ Well ls

/-- The input rows describe the vertical intersection *before* horizontal
erosion. Every row is correct, and no nonempty row is omitted. -/
def ExactVertical (W : Region) (b : Nat) (ls : List Line) : Prop :=
  (∀ t ∈ ls, ∀ x, Hit t.runs x ↔ Vert W b t.y x) ∧
  (∀ y x, Vert W b y x → ∃ t ∈ ls, t.y = y)

private theorem gaps_of_well (ls : List Line) (h : Well ls) :
    ∀ t ∈ ls, Gaps t.runs := by
  induction ls with
  | nil => simp
  | cons l ls ih =>
    rw [Well] at h
    intro t ht
    rcases List.mem_cons.mp ht with rfl | hm
    · exact h.1
    · exact ih h.2.2 _ hm

private def tag (y : Int) (xs : List Int) := xs.map (fun x => (x,y))

private theorem mem_tag (x y z : Int) (xs : List Int) :
    (x,y) ∈ tag z xs ↔ z = y ∧ x ∈ xs := by
  rw [tag, List.mem_map]
  constructor
  · rintro ⟨u, hu, he⟩
    cases he
    exact ⟨rfl, hu⟩
  · rintro ⟨rfl, hx⟩
    exact ⟨x, hx, rfl⟩

private theorem tag_nodup (y : Int) (xs : List Int) (h : xs.Nodup) :
    (tag y xs).Nodup := by
  induction xs with
  | nil => simp [tag]
  | cons x xs ih =>
    rw [List.nodup_cons] at h
    change ((x,y) :: tag y xs).Nodup
    rw [List.nodup_cons, mem_tag]
    exact ⟨fun t => h.1 t.2, ih h.2⟩

def enumerateCodes (a : Nat) : List Line → List (Int × Int)
  | [] => []
  | l :: ls => tag l.y (centers a l.runs) ++ enumerateCodes a ls

private theorem mem_enumerate (a : Nat) (ls : List Line) (x y : Int) :
    (x,y) ∈ enumerateCodes a ls ↔ ∃ t ∈ ls, t.y = y ∧ x ∈ centers a t.runs := by
  induction ls with
  | nil => simp [enumerateCodes]
  | cons l ls ih =>
    rw [enumerateCodes, List.mem_append, mem_tag, ih]
    constructor
    · rintro (hl | ⟨t, ht, hz⟩)
      · exact ⟨l, by simp, hl⟩
      · exact ⟨t, List.mem_cons.mpr (Or.inr ht), hz⟩
    · rintro ⟨t, ht, hz⟩
      rcases List.mem_cons.mp ht with rfl | hm
      · exact Or.inl hz
      · exact Or.inr ⟨t, hm, hz⟩

theorem enumerate_nodup (a : Nat) (ls : List Line) (hw : Well ls) :
    (enumerateCodes a ls).Nodup := by
  induction ls with
  | nil => simp [enumerateCodes]
  | cons l ls ih =>
    rw [Well] at hw
    rw [enumerateCodes]
    apply join_nodup _ _ (tag_nodup _ _ (centers_nodup a _ hw.1)) (ih hw.2.2)
    rintro ⟨x,y⟩ h₁ h₂
    have he := ((mem_tag _ _ _ _).mp h₁).1
    obtain ⟨t, ht, ht', _⟩ := (mem_enumerate _ _ _ _).mp h₂
    exact hw.2.1 t ht (he.trans ht'.symm)

theorem enumerate_correct (W : Region) (a b : Nat) (ls : List Line)
    (hw : Well ls) (hex : ExactVertical W b ls) (x y : Int) :
    (x,y) ∈ enumerateCodes a ls ↔ Erode W a b x y := by
  rw [mem_enumerate, erode_iff_across]
  constructor
  · rintro ⟨t, ht, rfl, hx⟩ u hu hu'
    exact (hex.1 t ht u).mp
      ((mem_centers a t.runs x (gaps_of_well ls hw t ht)).mp hx u hu hu')
  · intro ha
    obtain ⟨t, ht, hy⟩ := hex.2 y x (ha x (by omega) (by omega))
    refine ⟨t, ht, hy, (mem_centers a t.runs x (gaps_of_well ls hw t ht)).mpr ?_⟩
    intro u hu hu'
    apply (hex.1 t ht u).mpr
    rw [hy]
    exact ha u hu hu'

def widthSum (a : Nat) (ls : List Line) : Nat :=
  (ls.map (fun t => (t.runs.map (fun r => r.n - 2*a)).sum)).sum

theorem enumerate_length (a : Nat) (ls : List Line) :
    (enumerateCodes a ls).length = widthSum a ls := by
  unfold widthSum
  induction ls with
  | nil => rfl
  | cons l ls ih => simp [enumerateCodes, tag, centers_length, ih]

/-- Equation (37). Natural subtraction is the positive part. A length equals
the set's cardinality here because both exact membership and absence of
duplicates are proved. The row coverage hypothesis belongs to the input data. -/
theorem erosion_count (W : Region) (a b : Nat) (ls : List Line)
    (hw : Well ls) (hex : ExactVertical W b ls) :
    ∃ codes : List (Int × Int), codes.Nodup ∧
      (∀ x y, (x,y) ∈ codes ↔ Erode W a b x y) ∧
      codes.length = widthSum a ls :=
  ⟨enumerateCodes a ls, enumerate_nodup a ls hw,
    enumerate_correct W a b ls hw hex, enumerate_length a ls⟩

/-- Theorem 2, specialized to the union over all optimal histories. -/
theorem keepValue_count (F : Γ → Region) (a b : Nat) (ls : List Line)
    (hw : Well ls) (hex : ExactVertical (fun x y => ∃ g, F g x y) b ls) :
    ∃ codes : List (Int × Int), codes.Nodup ∧
      (∀ x y, (x,y) ∈ codes ↔ KeepValue F a b x y) ∧
      codes.length = widthSum a ls :=
  erosion_count _ _ _ _ hw hex

end Npc.Quant
