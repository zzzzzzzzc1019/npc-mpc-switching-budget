import Std

/-!
Offline NPC parameter search, Sections 3.4 and 5.3.

The comparison and search arguments are order theoretic. A parameter can be a
pair of real numbers, but these proofs do not depend on a choice of real-number
library. For integral affine scores we additionally prove the explicit signed
gap test. A state may include time, the latched command, and all running sums.
The transition function has no parameter argument. This is an important
restriction for the exact command-cell result.
-/
namespace Npc.Prefix

abbrev Action := Fin 27

/-- Only a total preorder is needed. Tied scores need not be equal objects. -/
structure Ranking (C : Type) where
  le : C → C → Prop
  refl : ∀ a, le a a
  trans : ∀ {a b c}, le a b → le b c → le a c
  total : ∀ a b, le a b ∨ le b a

variable {C X P : Type}

/-- A command cannot win a tie against a smaller command ID. -/
def Prefer (o : Ranking C) (f : Action → C) (a b : Action) : Prop :=
  o.le (f a) (f b) ∧ (b.val < a.val → ¬o.le (f b) (f a))

theorem prefer_self (o : Ranking C) (f : Action → C) (a : Action) :
    Prefer o f a a :=
  ⟨o.refl _, fun h => False.elim ((Nat.lt_irrefl _) h)⟩

theorem prefer_trans {o : Ranking C} {f : Action → C} {a b c : Action}
    (h : Prefer o f a b) (k : Prefer o f b c) : Prefer o f a c := by
  refine ⟨o.trans h.1 k.1, ?_⟩
  intro hca hrev
  by_cases hba : b.val < a.val
  · exact h.2 hba (o.trans k.1 hrev)
  · exact k.2 (by omega) (o.trans hrev h.1)

theorem prefer_total (o : Ranking C) (f : Action → C) (a b : Action) :
    Prefer o f a b ∨ Prefer o f b a := by
  by_cases hab : o.le (f a) (f b)
  · by_cases hba : o.le (f b) (f a)
    · by_cases h : b.val < a.val
      · exact .inr ⟨hba, fun k _ => by omega⟩
      · exact .inl ⟨hab, fun k _ => h k⟩
    · exact .inl ⟨hab, fun _ => hba⟩
  · exact .inr ⟨(o.total _ _).resolve_left hab, fun _ => hab⟩

theorem prefer_unique {o : Ranking C} {f : Action → C} {a b : Action}
    (h : Prefer o f a b) (k : Prefer o f b a) : a = b := by
  have hn : ¬ b.val < a.val := fun z => h.2 z k.1
  have hm : ¬ a.val < b.val := fun z => k.2 z h.1
  exact Fin.ext (by omega)

/-- The first legal action witnesses that the legal set is nonempty. -/
def Winner (o : Ranking C) (f : Action → C) (a₀ : Action)
    (rest : List Action) (a : Action) : Prop :=
  a ∈ a₀ :: rest ∧ ∀ b, b ∈ a₀ :: rest → Prefer o f a b

open Classical in
noncomputable def pick (o : Ranking C) (f : Action → C) (a₀ : Action) :
    List Action → Action
  | [] => a₀
  | b :: rest => if Prefer o f b (pick o f a₀ rest) then b else pick o f a₀ rest

theorem pick_wins (o : Ranking C) (f : Action → C) (a₀ : Action)
    (rest : List Action) : Winner o f a₀ rest (pick o f a₀ rest) := by
  induction rest with
  | nil =>
    constructor
    · simp [pick]
    · intro b hb
      have e : b = a₀ := by simpa using hb
      subst b
      exact prefer_self o f a₀
  | cons b rest ih =>
    have splitMem (c : Action) :
        c ∈ a₀ :: b :: rest ↔ c = b ∨ c ∈ a₀ :: rest := by
      simp only [List.mem_cons]
      exact or_left_comm
    rw [pick]
    split
    · rename_i h
      refine ⟨(splitMem _).2 (.inl rfl), ?_⟩
      intro c hc
      rcases (splitMem c).1 hc with rfl | hmem
      · exact prefer_self _ _ _
      · exact prefer_trans h (ih.2 c hmem)
    · rename_i h
      refine ⟨(splitMem _).2 (.inr ih.1), ?_⟩
      intro c hc
      rcases (splitMem c).1 hc with rfl | hmem
      · exact (prefer_total _ _ _ _).resolve_left h
      · exact ih.2 c hmem

theorem pick_eq_iff (o : Ranking C) (f : Action → C) (a₀ : Action)
    (rest : List Action) (a : Action) :
    pick o f a₀ rest = a ↔ Winner o f a₀ rest a := by
  have h := pick_wins o f a₀ rest
  constructor
  · intro e
    rw [← e]
    exact h
  · intro k
    exact prefer_unique (h.2 _ k.1) (k.2 _ h.1)

/-- The legal list and the physics are functions of the augmented state alone. -/
structure Loop (P X C : Type) where
  ord : Ranking C
  first : X → Action
  rest : X → List Action
  score : X → P → Action → C
  step : X → Action → X

namespace Loop

variable (L : Loop P X C)

noncomputable def choose (p : P) (x : X) :=
  pick L.ord (L.score x p) (L.first x) (L.rest x)

noncomputable def run (p : P) (x : X) : Nat → List Action
  | 0 => []
  | n+1 => L.choose p x :: run p (L.step x (L.choose p x)) n

/-- Compare along the given word, independently of the commands of the new run. -/
def Cell (p : P) (x : X) : List Action → Prop
  | [] => True
  | a :: tail => Winner L.ord (L.score x p) (L.first x) (L.rest x) a ∧
      Cell p (L.step x a) tail

/-- Eq. (29) along a whole command history, with its necessary strict facets. -/
theorem run_eq_iff_cell (p : P) (x : X) (word : List Action) :
    L.run p x word.length = word ↔ L.Cell p x word := by
  induction word generalizing x with
  | nil => simp [run, Cell]
  | cons a tail ih =>
    simp only [List.length_cons, run, List.cons.injEq, Cell]
    have hw : L.choose p x = a ↔
        Winner L.ord (L.score x p) (L.first x) (L.rest x) a :=
      pick_eq_iff _ _ _ _ _
    constructor
    · rintro ⟨ha, ht⟩
      rw [ha] at ht
      exact ⟨hw.mp ha, (ih _).mp ht⟩
    · rintro ⟨ha, ht⟩
      have hit := hw.mpr ha
      refine ⟨hit, ?_⟩
      rw [hit]
      exact (ih _).mpr ht

/-- Any quantity computed from the initial state and applied commands agrees. -/
theorem equal_observation {Z : Type} (readout : X → List Action → Z)
    {p q : P} {x : X} {word : List Action}
    (hp : L.Cell p x word) (hq : L.Cell q x word) :
    readout x (L.run p x word.length) = readout x (L.run q x word.length) := by
  rw [(L.run_eq_iff_cell _ _ _).mpr hp, (L.run_eq_iff_cell _ _ _).mpr hq]

end Loop

def intOrder : Ranking Int where
  le := fun a b => a ≤ b
  refl := fun _ => by omega
  trans := fun _ _ => by omega
  total := fun _ _ => by omega

/-- Exact integer form of (29) once common positive denominators are cleared.
    The score coefficients are the current, voltage, and switching terms. -/
theorem eq29_integer (I Z M : Action → Int) (v w : Int) (a b : Action) :
    Prefer intOrder (fun j => I j + v * Z j + w * M j) a b ↔
    (let gap := (I a - I b) + v * (Z a - Z b) + w * (M a - M b)
     if b.val < a.val then gap < 0 else gap ≤ 0) := by
  simp only [Prefer, intOrder, Int.mul_sub]
  split <;> omega

/-! Theorem 1. Use the threshold representation of min-max, so empty sets of
    possible histories fail the test even when a numerical minimum is undefined. -/

variable {D G H : Type}

/-- D = region, G = operating point, H = prefix record. The same p is shared
    by every operating point. The order can compare energies or errors. -/
structure Search (P D G H C : Type) where
  ord : Ranking C
  feasible : P → Prop
  value : P → C
  loss : P → G → C
  root : D → Prop
  child : Nat → D → D → Prop
  contains : Nat → D → P → Prop
  hardOK : Nat → D → Prop
  possible : Nat → D → G → H → Prop
  lower : Nat → D → G → H → C

namespace Search

variable (S : Search P D G H C)

/-- Local obligations through depth T. An initial physical cut need only
    cover feasible points in the prescribed sublevel, not all feasible points. -/
structure LocalChecks (U : C) (T : Nat) : Prop where
  covers : ∀ p, S.feasible p → S.ord.le (S.value p) U →
    ∃ d, S.root d ∧ S.contains 0 d p
  refinement : ∀ n d p, n < T → S.feasible p → S.ord.le (S.value p) U → S.contains n d p →
    ∃ e, S.child n d e ∧ S.contains (n+1) e p
  hard : ∀ n d p, n ≤ T → S.feasible p → S.contains n d p → S.hardOK n d
  prefixBound : ∀ n d p g, n ≤ T → S.feasible p → S.contains n d p →
    ∃ t, S.possible n d g t ∧ S.ord.le (S.lower n d g t) (S.loss p g)
  dominates : ∀ p g, S.ord.le (S.loss p g) (S.value p)

def Pass (n : Nat) (d : D) (U : C) : Prop :=
  ∀ g, ∃ t, S.possible n d g t ∧ S.ord.le (S.lower n d g t) U

/-- Connection with the numerical expression (30) when extrema are attained. -/
theorem pass_iff_maxmin (n : Nat) (d : D) (U K : C) (m : G → C)
    (attMin : ∀ g, ∃ t, S.possible n d g t ∧ S.lower n d g t = m g)
    (isMin : ∀ g t, S.possible n d g t → S.ord.le (m g) (S.lower n d g t))
    (attMax : ∃ g, m g = K)
    (isMax : ∀ g, S.ord.le (m g) K) :
    S.Pass n d U ↔ S.ord.le K U := by
  constructor
  · intro h
    obtain ⟨g, rfl⟩ := attMax
    obtain ⟨t, ht, hU⟩ := h g
    exact S.ord.trans (isMin g t ht) hU
  · intro h g
    obtain ⟨t, ht, he⟩ := attMin g
    refine ⟨t, ht, ?_⟩
    rw [he]
    exact S.ord.trans (isMax g) h

/-- The region must pass at every ancestor, not just at its final depth. -/
def Live (U : C) : Nat → D → Prop
  | 0, d => S.root d ∧ S.hardOK 0 d ∧ S.Pass 0 d U
  | n+1, d => (∃ c, Live U n c ∧ S.child n c d) ∧
      S.hardOK (n+1) d ∧ S.Pass (n+1) d U

def Survives (U : C) (n : Nat) (p : P) : Prop :=
  ∃ d, S.Live U n d ∧ S.contains n d p

def Optimal (p : P) : Prop :=
  S.feasible p ∧ ∀ q, S.feasible q → S.ord.le (S.value p) (S.value q)

theorem local_pass {U : C} {T n : Nat} (h : S.LocalChecks U T) (hn : n ≤ T) {d : D} {p : P}
    (feas : S.feasible p) (inCell : S.contains n d p)
    (leU : S.ord.le (S.value p) U) : S.Pass n d U := by
  intro g
  obtain ⟨t, ht, hb⟩ := h.prefixBound n d p g hn feas inCell
  exact ⟨t, ht, S.ord.trans hb (S.ord.trans (h.dominates p g) leU)⟩

/-- Second inclusion of (31). No feasible witness is needed for this part. -/
theorem keep_sublevel {U : C} {T : Nat} (h : S.LocalChecks U T) {p : P}
    (feas : S.feasible p) (leU : S.ord.le (S.value p) U) (n : Nat) (hn : n ≤ T) :
    S.Survives U n p := by
  induction n with
  | zero =>
    obtain ⟨d, hd, hp⟩ := h.covers p feas leU
    refine ⟨d, ?_, hp⟩
    rw [Live]
    exact ⟨hd, h.hard _ _ _ hn feas hp, S.local_pass h hn feas hp leU⟩
  | succ n ih =>
    obtain ⟨d, hd, hp⟩ := ih (by omega)
    obtain ⟨e, he, hpe⟩ := h.refinement n d p hn feas leU hp
    refine ⟨e, ?_, hpe⟩
    rw [Live]
    exact ⟨⟨d, hd, he⟩, h.hard _ _ _ hn feas hpe, S.local_pass h hn feas hpe leU⟩

/-- Both inclusions of (31), for every tied optimum and every depth. -/
theorem theorem1 {U : C} {T : Nat} (h : S.LocalChecks U T)
    (witness : ∃ q, S.feasible q ∧ S.ord.le (S.value q) U)
    {p : P} (best : S.Optimal p) :
    (S.feasible p ∧ S.ord.le (S.value p) U) ∧ ∀ n, n ≤ T → S.Survives U n p := by
  obtain ⟨q, ok, upper⟩ := witness
  have hp := S.ord.trans (best.2 q ok) upper
  exact ⟨⟨best.1, hp⟩, S.keep_sublevel h best.1 hp⟩

end Search

/-- In the units of the search, an integral lower bound on the energy of the
    non-overlapping suffix can be added, retaining equality with the cap. -/
theorem suffix_energy_safe (spent future : List Nat) (lb U : Nat)
    (h : lb ≤ future.sum) (ok : (spent ++ future).sum ≤ U) :
    spent.sum + lb ≤ U := by
  have hsum : (spent ++ future).sum = spent.sum + future.sum := by
    clear ok
    induction spent with
    | nil => simp
    | cons x xs ih =>
      simp only [List.cons_append, List.sum_cons, Nat.add_assoc]
      exact congrArg (x + ·) ih
  rw [hsum] at ok
  omega

/-- A violation of an already completed window survives arbitrary appended
    events. Use one event vector per device, or use the total event series. -/
theorem window_failure_persists (seen later : List Nat) (j n B : Nat)
    (full : j + n ≤ seen.length)
    (bad : B < ((seen.drop j).take n).sum) :
    B < (((seen ++ later).drop j).take n).sum := by
  rw [List.drop_append_of_le_length (show j ≤ seen.length by omega),
      List.take_append_of_le_length (show n ≤ (seen.drop j).length by
        rw [List.length_drop]
        omega)]
  exact bad

end Npc.Prefix
