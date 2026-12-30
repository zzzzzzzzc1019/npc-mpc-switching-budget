import Npc.Terminal
import Npc.Prefix

/- Scheme II. W is the parameter domain (intended: all nonnegative real
pairs). Feasibility and optimality quantify over W, never over the grid.
The plant and the cost are fixed. The external controller supplies a trace
and a write operation. See Audit for the exact missing verification tasks. -/
namespace Npc.Global
open Npc.Data Npc.Terminal Npc.Envelope Npc.Circuit
open Npc.Scale (Plant Reference)
noncomputable section
variable {W D H : Type}

structure Model (W : Type) where
  ref : Reference
  run : W → Joint
  write9 : Nat → Nat → W
  vBin : W → Nat
  qBin : W → Nat

def base (m : Model W) (x : W) := physical m.ref (m.run x)
def ok (m : Model W) (h : Nat) (x : W) := base m x ∧ Device (m.run x) h
def score (m : Model W) (x : W) := cost m.ref (m.run x)
def best (m : Model W) (h : Nat) (x : W) :=
  ok m h x ∧ ∀ y, ok m h y → score m x ≤ score m y
def AtMinimum (m : Model W) (h val : Nat) :=
  (∃ x, ok m h x ∧ score m x = val) ∧ ∀ x, ok m h x → val ≤ score m x
def representative (m : Model W) (p : Point) := m.write9 p.v p.w

structure Tree (W D H : Type) where
  root : D → Prop
  child : Nat → D → D → Prop
  inside : Nat → D → W → Prop
  keep : Nat → D → Prop
  path : Nat → D → Plant → H → Prop
  lower : Nat → D → Plant → H → Nat
  depth : Nat

def part (m : Model W) (x : W) (s : Plant) := energy m.ref s (word (m.run x) s)
def search (m : Model W) (t : Tree W D H) : Prefix.Search W D Plant H Nat where
  ord := ⟨Nat.le, Nat.le_refl, fun a b => Nat.le_trans a b, Nat.le_total⟩
  feasible := base m
  value := score m
  loss := part m
  root := t.root
  child := t.child
  contains := t.inside
  hardOK := t.keep
  possible := t.path
  lower := t.lower

theorem dominated (m : Model W) (x : W) (s : Plant) : part m x s ≤ score m x := by
  cases s <;> simp only [part, word, score, cost] <;> omega

/-- No min, argmin or required optimum is a field. The remaining input
    obligations concern the numerical certificates and controller semantics. -/
structure Audit (m : Model W) (t : Tree W D H) : Prop where
  blocks : ∀ x, base m x → BlockInputs unit (m.vBin x) (m.qBin x) (part m x .low)
  start : ∀ x, base m x → score m x ≤ cut → band (m.vBin x) (m.qBin x) →
    ∃ d, t.root d ∧ t.inside 0 d x
  split : ∀ n d x, n < t.depth → base m x → score m x ≤ cut → t.inside n d x →
    ∃ e, t.child n d e ∧ t.inside (n+1) e x
  hard : ∀ n d x, n ≤ t.depth → base m x → t.inside n d x → t.keep n d
  lower : ∀ n d x s, n ≤ t.depth → base m x → t.inside n d x →
    ∃ u, t.path n d s u ∧ t.lower n d s u ≤ part m x s
  exportLeaf : ∀ d x, (search m t).Live cut t.depth d → t.inside t.depth d x →
    Recorded (m.run x)
  reproduce : ∀ p ∈ points, m.run (representative m p) = p.word
  enclose : ∀ p ∈ points, Enclosed m.ref p

theorem local_checks {m : Model W} {t : Tree W D H} (a : Audit m t) :
    (search m t).LocalChecks cut t.depth := by
  refine ⟨?_,a.split,a.hard,a.lower,dominated m⟩
  intro x b u
  exact a.start x b u (region unit_pos (a.blocks x b) (Nat.le_trans (dominated m x .low) u))

theorem archive_covers {m : Model W} {t : Tree W D H} (a : Audit m t)
    {x : W} (b : base m x) (u : score m x ≤ cut) : Recorded (m.run x) := by
  obtain ⟨d,l,i⟩ := (search m t).keep_sublevel (local_checks a) b u t.depth (Nat.le_refl _)
  exact a.exportLeaf d x l i

theorem extract {m : Model W} {t : Tree W D H} (a : Audit m t)
    {x : W} {h : Nat} (f : ok m h x) (u : score m x ≤ cut) (hh : h ≤ 149) :
    ∃ p ∈ points, m.run x = p.word ∧ p.dev ≤ h :=
  filter_archive (archive_covers a f.1 u) f.2 hh

theorem sublevel_exact {m : Model W} {t : Tree W D H} (a : Audit m t)
    {x : W} {h : Nat} (f : ok m h x) (u : score m x ≤ cut) (hh : h ≤ 149) :
    score m x = optimumCandidate m.ref := by
  obtain ⟨p,hp,hx,_⟩ := extract a f u hh
  unfold score
  rw [hx]
  exact equal_cost hp (a.enclose p hp)

theorem bound {m : Model W} {t : Tree W D H} (a : Audit m t) :
    rmsBound unit lo ≤ optimumCandidate m.ref ∧
    optimumCandidate m.ref ≤ rmsBound unit hi ∧ optimumCandidate m.ref < cut :=
  bracket (a.enclose r0 (by simp [points]))

theorem no_better {m : Model W} {t : Tree W D H} (a : Audit m t)
    {h : Nat} (hh : h ≤ 149) (x : W) (hx : ok m h x) :
    optimumCandidate m.ref ≤ score m x := by
  by_cases u : score m x ≤ cut
  · rw [sublevel_exact a hx u hh]; exact Nat.le_refl _
  · exact Nat.le_trans (Nat.le_of_lt (bound a).2.2) (Nat.le_of_not_ge u)

theorem below147 {m : Model W} {t : Tree W D H} (a : Audit m t)
    {h : Nat} (hh : h < 147) (x : W) (hx : ok m h x) : cut < score m x := by
  apply Nat.lt_of_not_le
  intro hu
  obtain ⟨p,hp,_,ph⟩ := extract a hx hu (by omega)
  exact (Nat.not_le_of_lt hh) (Nat.le_trans (point_comparisons p hp).2.1 ph)

end
end Npc.Global
