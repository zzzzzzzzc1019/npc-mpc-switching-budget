import Npc.Result

/- A concrete, noncomputable controller model. Each nonnegative weight is
   presented by a bounded stream of lower rational approximants. A score
   is the lower cut of the supremum over independent pairs of approximants.
   No float tolerance is used in the tie rule. The equivalence to an external
   real-number implementation is a separate issue. -/
namespace Npc.Controller
open Npc.Prefix Npc.Scale Npc.Circuit Npc.Global
noncomputable section

structure Fraction where
  n : Nat
  d : Nat
  pos : 0 < d

def Below (x y : Fraction) : Prop := x.n * y.d < y.n * x.d

theorem chain {x y z : Fraction} (a : Below x y) (b : ¬Below z y) : Below x z := by
  unfold Below at *
  have h := Nat.mul_lt_mul_of_pos_right a z.pos
  have k := Nat.mul_le_mul_right x.d (Nat.le_of_not_gt b)
  rw [Nat.mul_right_comm x.n,Nat.mul_right_comm y.n] at h
  rw [Nat.mul_right_comm z.n] at k
  exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_lt_of_le h k)

abbrev Key := Nat → Nat → Fraction
def Cut (u : Key) (a : Fraction) : Prop := ∃ i j, Below a (u i j)
def weak (u v : Key) := ∀ a, Cut u a → Cut v a

theorem compare (u v : Key) : weak u v ∨ weak v u := by
  by_cases ok : weak u v
  · exact .inl ok
  · right
    intro a h
    apply Classical.byContradiction
    intro no
    apply ok
    intro b high
    obtain ⟨i,j,x⟩ := high
    obtain ⟨k,l,y⟩ := h
    have ba : Below b a := chain x (fun e => no ⟨i,j,e⟩)
    exact ⟨k,l,chain ba (fun inv => Nat.lt_asymm y inv)⟩

def order : Ranking Key :=
  ⟨weak, fun _ _ h => h, fun uv vw a h => vw a (uv a h), compare⟩

theorem constant_order (x y : Fraction) :
    weak (fun _ _ => x) (fun _ _ => y) ↔ x.n * y.d ≤ y.n * x.d := by
  constructor
  · intro h
    apply Nat.le_of_not_gt
    intro z
    obtain ⟨_,_,hh⟩ := h y ⟨0,0,z⟩
    exact Nat.lt_irrefl _ hh
  · intro h a c
    obtain ⟨_,_,b⟩ := c
    exact ⟨0,0,chain b (Nat.not_lt_of_ge h)⟩

/-- The supremum lies in [whole,whole+1), since a single common rational
    upper bound strictly below whole+1 is required. -/
structure Amount where
  seq : Nat → Fraction
  whole : Nat
  reaches : whole * (seq 0).d ≤ (seq 0).n
  bounded : ∃ u : Fraction, u.n < (whole+1)*u.d ∧ ∀ i, ¬Below u (seq i)

def exact (x : Fraction) : Amount where
  seq := fun _ => x
  whole := x.n / x.d
  reaches := Nat.div_mul_le_self _ _
  bounded := by
    refine ⟨x,?_, fun _ => Nat.lt_irrefl _⟩
    rw [Nat.succ_mul]
    have := Nat.mod_add_div x.n x.d
    rw [Nat.mul_comm x.d] at this
    have := Nat.mod_lt x.n x.pos
    omega

structure Weights where
  v : Amount
  q : Amount

/-- q = 10000 w / 6. The write operation is on v,w in billionths. -/
def write (x y : Nat) : Weights :=
  ⟨exact ⟨x,10^9,by decide⟩,exact ⟨y,600000,by decide⟩⟩

structure Frame where
  t : Nat
  x : State
  latch : Action

def predicted (r : Reference) (z : Frame) (a : Action) : State :=
  let next := advance .nominal z.x (r z.t) (decode z.latch.val)
  advance .nominal next (r (z.t+1)) (decode a.val)

def moves (x y : Action) : Nat :=
  let f := fun (i : Scale.Phase) => if decode x.val i = decode y.val i then 0 else 1
  f 0 + f 1 + f 2

/-- The three nonnegative terms X, v Z, q m after multiplying (3) by 10000.
    Squared rational states have nonnegative numerators. -/
def raw (X Z : Q) (m : Nat) (v q : Fraction) : Fraction :=
  ⟨X.num.natAbs * Z.den * v.d * q.d + v.n * Z.num.natAbs * X.den * q.d +
    q.n * m * X.den * Z.den * v.d,
   X.den * Z.den * v.d * q.d,
   Nat.mul_pos (Nat.mul_pos (Nat.mul_pos X.pos Z.pos) v.pos) q.pos⟩

def stage (r : Reference) (z : Frame) (c : Weights) (a : Action) : Key :=
  let x := predicted r z a
  fun i j => raw (loss x (r (z.t+2))) x.d.square (moves z.latch a) (c.v.seq i) (c.q.seq j)

def allowed (p a : Action) : Prop := adjacent (decode p.val) (decode a.val)
open Classical in
def options (p : Action) := (List.finRange 27).filter (fun a => decide (allowed p a))

theorem legal_list (p a : Action) : a ∈ options p ↔ allowed p a := by
  have h : a ∈ List.finRange 27 := by
    refine List.mem_iff_getElem.mpr ⟨a.val, by simp, ?_⟩
    rw [List.getElem_finRange]
    rfl
  simp [options, h]

def initial (r : Reference) : Frame := ⟨0,start r,22⟩
def law (r : Reference) (s : Plant) : Loop Weights Frame Key where
  ord := order
  first := Frame.latch
  rest := fun z => options z.latch
  score := stage r
  step := fun z a => ⟨z.t+1,advance s z.x (r z.t) (decode z.latch.val),a⟩

theorem admissible (r : Reference) (s : Plant) (z : Frame) (c : Weights) :
    allowed z.latch ((law r s).choose c z) := by
  have h := (pick_wins order (stage r z c) z.latch (options z.latch)).1
  change (law r s).choose c z ∈ z.latch :: options z.latch at h
  cases List.mem_cons.mp h with
  | inl eq => rw [eq]; intro i; exact ⟨Nat.le_succ _,Nat.le_succ _⟩
  | inr mem => exact (legal_list _ _).mp mem

def pack : List Action → Nat
  | [] => 0
  | a::xs => a.val + 32 * pack xs

theorem unpack (xs : List Action) (k : Nat) (hk : k < xs.length) :
    Window.cmd (pack xs) k = xs[k].val := by
  induction xs generalizing k with
  | nil => simp at hk
  | cons a xs ih =>
    have lt : a.val < 32 := Nat.lt_trans a.isLt (by decide : 27 < 32)
    cases k with
    | zero =>
      rw [Window.cmd, Nat.shiftRight_eq_div_pow, pack, Nat.mul_zero, Nat.pow_zero,
        Nat.div_one, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt lt, List.getElem_cons_zero]
    | succ k =>
      rw [List.getElem_cons_succ, ← ih k (by simpa using hk)]
      rw [Window.cmd,Window.cmd,Nat.shiftRight_eq_div_pow,Nat.shiftRight_eq_div_pow,
        Nat.mul_succ, Nat.add_comm (5*k), Nat.pow_add, ← Nat.div_div_eq_div_mul, pack]
      change (((a.val + 32 * pack xs) / 32) / (2^(5*k))) % 32 = _
      rw [Nat.add_mul_div_left _ _ (by decide : 0 < 32), Nat.div_eq_of_lt lt, Nat.zero_add]

theorem run_length (r : Reference) (s : Plant) (c : Weights) (z : Frame) (n : Nat) :
    ((law r s).run c z n).length = n := by
  induction n generalizing z with
  | zero => rfl
  | succ n ih => rw [Loop.run, List.length_cons, ih]

def sequence (r : Reference) (s : Plant) (c : Weights) :=
  pack ((law r s).run c (initial r) 4000)

theorem digit_eq (r : Reference) (s : Plant) (c : Weights) (k : Nat) (hk : k < 4000) :
    Window.cmd (sequence r s c) k =
    (((law r s).run c (initial r) 4000)[k]'(by rw [run_length]; exact hk)).val :=
  unpack _ _ _

def m2 (r : Reference) : Model Weights where
  ref := r
  run := fun c => ⟨sequence r .low c,sequence r .high c,sequence r .nominal c⟩
  write9 := write
  vBin := fun c => c.v.whole
  qBin := fun c => c.q.whole

theorem cell_iff (r : Reference) (s : Plant) (c : Weights) (xs : List Action)
    (n : xs.length = 4000) :
    (law r s).run c (initial r) 4000 = xs ↔ (law r s).Cell c (initial r) xs := by
  rw [← n]
  exact (law r s).run_eq_iff_cell c (initial r) xs

/-- Specialization of proposition 5 with an explicit controller and plant.
    The missing physical/tree/refinement input remains a named parameter. -/
theorem conditional_paper2 {D H : Type} (r : Reference) (t : Tree Weights D H)
    (cert : Audit (m2 r) t) :
    AtMinimum (m2 r) 148 (Terminal.optimumCandidate r) ∧
    Envelope.rmsBound Terminal.unit Envelope.lo ≤ Terminal.optimumCandidate r ∧
    Terminal.optimumCandidate r ≤ Envelope.rmsBound Terminal.unit Envelope.hi ∧
    (Data.points.map Data.Point.word).length = 6 ∧ (Data.points.map Data.Point.word).Nodup ∧
    ∀ j, (∃ x, best (m2 r) 148 x ∧ (m2 r).run x = j) ↔ j ∈ Data.points.map Data.Point.word :=
  Result.proposition5 cert

end
end Npc.Controller
