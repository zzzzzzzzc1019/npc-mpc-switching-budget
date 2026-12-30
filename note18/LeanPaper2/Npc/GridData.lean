import Std

/-!
# Quantized commands in the six terminal histories

The external input is a list of inclusive integer rows and three device peaks
per history. This file checks cardinalities *of those tables*. Completeness
of the search and the physical meaning of each table are separate obligations.
The coordinates are (10^6 v, 10^6 w). Both perturbations are fixed for a run.
-/

namespace Npc.GridData

structure Row where
  y  : Int
  lo : Int
  hi : Int
  deriving DecidableEq

-- BEGIN SIX.JSON INPUT
-- Source file SHA-256 773d3fabe2a04434922cd00038fcf4347e75da95ee4404f6cf1918085164457f
def grid1 : List Row := [⟨6197, 465697, 465786⟩]
def grid2 : List Row := [⟨6197, 465787, 466260⟩,
  ⟨6198, 465772, 466260⟩,
  ⟨6199, 465847, 466260⟩,
  ⟨6200, 465923, 466260⟩,
  ⟨6201, 465998, 466260⟩,
  ⟨6202, 466073, 466081⟩]
def grid3 : List Row := []
def grid4 : List Row := [⟨6202, 465765, 466072⟩]
def grid5 : List Row := [⟨6197, 465389, 465696⟩,
  ⟨6198, 465464, 465582⟩]
def grid6 : List Row := [⟨6198, 465583, 465771⟩,
  ⟨6199, 465540, 465846⟩,
  ⟨6200, 465615, 465922⟩,
  ⟨6201, 465690, 465997⟩]
def histories : List (List Nat × List Row) := [
  ([140, 148, 142], grid1),
  ([140, 148, 142], grid2),
  ([140, 148, 142], grid3),
  ([140, 148, 142], grid4),
  ([140, 147, 142], grid5),
  ([140, 147, 142], grid6)]
-- END SIX.JSON INPUT

/-- A Cartesian lattice point belongs to an inclusive row. -/
def Row.has (r : Row) (x y : Int) : Prop := y = r.y ∧ r.lo ≤ x ∧ x ≤ r.hi

def covers (rs : List Row) (x y : Int) : Prop :=
  ∃ r ∈ rs, r.has x y

def robust (P : Int → Int → Prop) (x y : Int) : Prop :=
  ∀ i j : Int, x - 1 ≤ i → i ≤ x + 1 → y - 1 ≤ j → j ≤ y + 1 → P i j

/-- Exact cardinality via a duplicate-free exhaustive enumeration. -/
def HasSize (P : Int → Int → Prop) (n : Nat) : Prop :=
  ∃ ps : List (Int × Int), ps.Nodup ∧ ps.length = n ∧ ∀ x y, (x,y) ∈ ps ↔ P x y

def Row.width (r : Row) := (r.hi + 1 - r.lo).toNat

def Row.points (r : Row) : List (Int × Int) :=
  (List.range r.width).map (fun (k : Nat) => (r.lo + (k : Int), r.y))

theorem row_mem (r : Row) (x y : Int) : (x,y) ∈ r.points ↔ r.has x y := by
  simp only [Row.points, List.mem_map, List.mem_range, Prod.mk.injEq, Row.width, Row.has]
  constructor
  · rintro ⟨k, hk, h₁, h₂⟩
    omega
  · rintro ⟨h₁, h₂, h₃⟩
    exact ⟨(x-r.lo).toNat, by omega, by omega, by omega⟩

theorem row_nodup (r : Row) : r.points.Nodup := by
  unfold Row.points List.Nodup
  apply List.pairwise_map.mpr
  refine List.Pairwise.imp ?_ List.nodup_range
  intro a b ne h
  simp only [Prod.mk.injEq] at h
  omega

abbrev apart (a b : Row) : Prop := a.y ≠ b.y ∨ a.hi < b.lo ∨ b.hi < a.lo

theorem rows_mem (rs : List Row) (x y : Int) :
    (x,y) ∈ rs.flatMap Row.points ↔ covers rs x y := by
  simp only [List.mem_flatMap, row_mem, covers]

theorem rows_nodup (rs : List Row) (h : rs.Pairwise apart) :
    (rs.flatMap Row.points).Nodup := by
  induction rs with
  | nil => simp
  | cons a t ih =>
    obtain ⟨ha, ht⟩ := List.pairwise_cons.mp h
    rw [List.flatMap_cons]
    unfold List.Nodup
    apply List.pairwise_append.mpr
    refine ⟨row_nodup a, ih ht, ?_⟩
    intro p hp q hpt he
    subst q
    rcases p with ⟨x,y⟩
    obtain ⟨b,hb,hh⟩ := (rows_mem t x y).mp hpt
    have hs := ha b hb
    have hh' := (row_mem a x y).mp hp
    unfold Row.has at hh hh'
    unfold apart at hs
    omega

theorem size_of_rows {P : Int → Int → Prop} {n : Nat} (rs : List Row)
    (eqv : ∀ x y, P x y ↔ covers rs x y) (disj : rs.Pairwise apart)
    (total : (rs.map Row.width).sum = n) : HasSize P n := by
  refine ⟨rs.flatMap Row.points, rows_nodup rs disj, ?_, fun x y =>
    (rows_mem rs x y).trans (eqv x y).symm⟩
  rw [← total]
  clear disj total eqv
  induction rs with
  | nil => rfl
  | cons a t ih =>
    rw [List.flatMap_cons, List.length_append, ih]
    simp [Row.points]

/- The following operator computes the centres of all 3×3 boxes. If y is
   unique in the input, the horizontal section is already a single run. -/
abbrev ordered (rs : List Row) : Prop := rs.Pairwise (fun a b => a.y < b.y)

theorem same_row {rs : List Row} (ho : ordered rs) {r s : Row}
    (hr : r ∈ rs) (hs : s ∈ rs) (he : r.y = s.y) : r = s := by
  induction rs with
  | nil => simp at hr
  | cons a as ih =>
    obtain ⟨ha, ht⟩ := List.pairwise_cons.mp ho
    rcases List.mem_cons.mp hr with hr|hr <;> rcases List.mem_cons.mp hs with hs|hs
    · exact hr.trans hs.symm
    · subst r
      have h := ha s hs
      omega
    · subst s
      have h := ha r hr
      omega
    · exact ih ht hr hs

def shrink (a b c : Row) : Row :=
  ⟨b.y, max a.lo (max b.lo c.lo) + 1, min a.hi (min b.hi c.hi) - 1⟩

def joinRows (a b c : Row) : List Row :=
  if a.y + 1 = b.y ∧ b.y + 1 = c.y then [shrink a b c] else []

def erode (rs : List Row) : List Row :=
  rs.flatMap fun a => rs.flatMap fun b => rs.flatMap fun c => joinRows a b c

theorem mem_erode (u : Row) (rs : List Row) :
    u ∈ erode rs ↔ ∃ a ∈ rs, ∃ b ∈ rs, ∃ c ∈ rs,
      a.y + 1 = b.y ∧ b.y + 1 = c.y ∧ u = shrink a b c := by
  have step (a b c : Row) : u ∈ joinRows a b c ↔
      a.y + 1 = b.y ∧ b.y + 1 = c.y ∧ u = shrink a b c := by
    unfold joinRows
    split <;> simp_all [and_assoc]
  simp only [erode, List.mem_flatMap, step]

theorem box_iff {rs : List Row} (ho : ordered rs) (x y : Int) :
    robust (covers rs) x y ↔ covers (erode rs) x y := by
  constructor
  · intro h
    have line (z : Int) (l : y - 1 ≤ z) (u : z ≤ y + 1) :
        ∃ a ∈ rs, z = a.y ∧ a.lo ≤ x - 1 ∧ x + 1 ≤ a.hi := by
      obtain ⟨a,ha,hz,hL,_⟩ := h (x-1) z (by omega) (by omega) l u
      obtain ⟨b,hb,hz',_,hU⟩ := h (x+1) z (by omega) (by omega) l u
      have he := same_row ho ha hb (hz.symm.trans hz')
      subst b
      exact ⟨a,ha,hz,hL,hU⟩
    obtain ⟨a,ha,ya,la,ua⟩ := line (y-1) (by omega) (by omega)
    obtain ⟨b,hb,yb,lb,ub⟩ := line y (by omega) (by omega)
    obtain ⟨c,hc,yc,lc,uc⟩ := line (y+1) (by omega) (by omega)
    refine ⟨shrink a b c, (mem_erode _ _).mpr
      ⟨a,ha,b,hb,c,hc,by omega,by omega,rfl⟩, ?_⟩
    simp only [Row.has, shrink]
    omega
  · rintro ⟨u,hu,hit⟩ i j li ui lj uj
    obtain ⟨a,ha,b,hb,c,hc,hab,hbc,rfl⟩ := (mem_erode _ _).mp hu
    simp only [Row.has, shrink] at hit
    have hj : j = a.y ∨ j = b.y ∨ j = c.y := by omega
    rcases hj with hj|hj|hj
    · exact ⟨a,ha,hj,by omega,by omega⟩
    · exact ⟨b,hb,hj,by omega,by omega⟩
    · exact ⟨c,hc,hj,by omega,by omega⟩

/- Only the following data-dependent step needs the physical table. For each
   history take the maximum device count over all three operating points. -/
def active (h : Nat) : List (List Row) :=
  (histories.filter fun hist => hist.1.all (fun p => decide (p ≤ h))).map Prod.snd

def feasible (h : Nat) := covers ((active h).flatMap id)

def sameCommand (h : Nat) (x y : Int) : Prop :=
  ∃ c ∈ active h, robust (covers c) x y

theorem sameCommand_iff (h : Nat) (ho : ∀ c ∈ active h, ordered c) (x y : Int) :
    sameCommand h x y ↔ covers ((active h).flatMap erode) x y := by
  constructor
  · rintro ⟨c,hc,hbox⟩
    obtain ⟨r,hr,hit⟩ := (box_iff (ho c hc) x y).mp hbox
    exact ⟨r,List.mem_flatMap.mpr ⟨c,hc,hr⟩,hit⟩
  · rintro ⟨r,hr,hit⟩
    obtain ⟨c,hc,hm⟩ := List.mem_flatMap.mp hr
    exact ⟨c,hc,(box_iff (ho c hc) x y).mpr ⟨r,hm,hit⟩⟩

def merged147 : List Row := [
  ⟨6197,465389,465696⟩, ⟨6198,465464,465771⟩,
  ⟨6199,465540,465846⟩, ⟨6200,465615,465922⟩,
  ⟨6201,465690,465997⟩]

def merged148 : List Row := [
  ⟨6197,465389,466260⟩, ⟨6198,465464,466260⟩,
  ⟨6199,465540,466260⟩, ⟨6200,465615,466260⟩,
  ⟨6201,465690,466260⟩, ⟨6202,465765,466081⟩]

theorem active147 : active 147 = [grid5,grid6] := by decide +kernel
theorem active148 : active 148 = [grid1,grid2,grid3,grid4,grid5,grid6] := by decide +kernel
theorem active149 : active 149 = active 148 := by decide +kernel

theorem merge147 (x y : Int) : feasible 147 x y ↔ covers merged147 x y := by
  simp [feasible,active147,merged147,grid5,grid6,covers,Row.has]
  omega

theorem merge148 (x y : Int) : feasible 148 x y ↔ covers merged148 x y := by
  simp [feasible,active148,merged148,grid1,grid2,grid3,grid4,grid5,grid6,covers,Row.has]
  by_cases h₁ : y = 6197
  · subst y; simp +decide; omega
  by_cases h₂ : y = 6198
  · subst y; simp +decide; omega
  by_cases h₃ : y = 6199
  · subst y; simp +decide; omega
  by_cases h₄ : y = 6200
  · subst y; simp +decide; omega
  by_cases h₅ : y = 6201
  · subst y; simp +decide; omega
  by_cases h₆ : y = 6202
  · subst y; simp +decide; omega
  simp [h₁,h₂,h₃,h₄,h₅,h₆]

theorem sizes :
    HasSize (covers grid1) 90 ∧ HasSize (covers grid2) 1987 ∧
    HasSize (covers grid3) 0 ∧ HasSize (covers grid4) 308 ∧
    HasSize (covers grid5) 427 ∧ HasSize (covers grid6) 1112 := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  all_goals apply size_of_rows _ (fun _ _ => Iff.rfl) <;> decide +kernel

def summary (h n v c : Nat) : Prop :=
  HasSize (feasible h) n ∧ HasSize (robust (feasible h)) v ∧ HasSize (sameCommand h) c

theorem from_merged (h n v c : Nat) (ts : List Row)
    (eqv : ∀ x y, feasible h x y ↔ covers ts x y)
    (o : ordered ts) (ho : ∀ r ∈ active h, ordered r)
    (d₀ : ts.Pairwise apart) (d₁ : (erode ts).Pairwise apart)
    (d₂ : ((active h).flatMap erode).Pairwise apart)
    (s₀ : (ts.map Row.width).sum = n)
    (s₁ : ((erode ts).map Row.width).sum = v)
    (s₂ : (((active h).flatMap erode).map Row.width).sum = c) :
    summary h n v c := by
  refine ⟨size_of_rows ts eqv d₀ s₀, size_of_rows (erode ts) ?_ d₁ s₁,
          size_of_rows _ (sameCommand_iff h ho) d₂ s₂⟩
  intro x y
  rw [show feasible h = covers ts from funext fun a => funext fun b => propext (eqv a b)]
  exact box_iff o x y

theorem table147 : summary 147 1539 465 310 := by
  apply from_merged 147 1539 465 310 merged147 merge147
  all_goals try simp only [active147, List.forall_mem_cons, List.not_mem_nil, false_implies,
                          implies_true, and_true]
  all_goals decide +kernel

theorem table148 : summary 148 3924 2247 1326 := by
  apply from_merged 148 3924 2247 1326 merged148 merge148
  all_goals try simp only [active148, List.forall_mem_cons, List.not_mem_nil, false_implies,
                          implies_true, and_true]
  all_goals decide +kernel

theorem table149 : summary 149 3924 2247 1326 := by
  have t := table148
  unfold summary feasible sameCommand at t ⊢
  rw [active149]
  exact t

end Npc.GridData
