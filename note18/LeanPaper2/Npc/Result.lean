import Npc.Global
import Npc.Legal
import Npc.Gates0
import Npc.Gates1
import Npc.Gates2
import Npc.Gates3
import Npc.Gates4
import Npc.Gates5
import Npc.Gates6

namespace Npc.Result
open Npc.Data Npc.Window Npc.Terminal Npc.Global Npc.Circuit Npc.Envelope
noncomputable section
variable {W D H : Type} {m : Model W} {t : Tree W D H}

/-- Kernel evaluation over all 7 different 4000-command strings, each of
    the 12 devices, and all 2001 starts. No numerical controller hypothesis. -/
theorem peak_upper : ∀ p ∈ points, Device p.word p.dev := by
  intro p hp
  simp only [points, List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with h|h|h|h|h|h <;> subst p
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok1,weaken Gates.ok2 (by decide)⟩
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok1,weaken Gates.ok3 (by decide)⟩
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok1,weaken Gates.ok4 (by decide)⟩
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok5,weaken Gates.ok3 (by decide)⟩
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok6,weaken Gates.ok2 (by decide)⟩
  · exact ⟨weaken Gates.ok0 (by decide),Gates.ok6,weaken Gates.ok3 (by decide)⟩

theorem peak_exact (p : Point) (hp : p ∈ points) (h : Nat) :
    Device p.word h ↔ p.dev ≤ h :=
  ⟨fun ok => PeakLower.from_high p hp h ok.2.1, (peak_upper p hp).weaken⟩

theorem total_and_legal (p : Point) (hp : p ∈ points) (s : Scale.Plant) :
    legal (word p.word s) ∧ totalOK (word p.word s) 1776 := by
  have h := (peak_upper p hp).weaken (point_comparisons p hp).1
  refine ⟨Legal.all_legal p hp s, ?_⟩
  cases s
  · exact each_implies_total h.1
  · exact each_implies_total h.2.2
  · exact each_implies_total h.2.1

theorem count_accepted :
    archive.length = 773 ∧ retained.length = 6 ∧
    (retained.map Point.word).Nodup ∧ archive.length - retained.length = 767 := by
  rw [archived, retained_eq]
  decide +kernel

theorem available (a : Audit m t) {p : Point} (hp : p ∈ points)
    {h : Nat} (le : p.dev ≤ h) :
    ok m h (representative m p) ∧ score m (representative m p) = optimumCandidate m.ref := by
  unfold ok base score
  rw [a.reproduce p hp]
  have hv := a.enclose p hp
  refine ⟨⟨?_, (peak_exact p hp h).mpr le⟩, equal_cost hp hv⟩
  apply to_physical (total:=1776) (volt24:=p.volt24) _ (by decide) (point_comparisons p hp).2.2.1
  intro s
  exact ⟨(total_and_legal p hp s).1,(total_and_legal p hp s).2,hv.voltage s⟩

/-- The plateau is a theorem of the stated audit obligations, not a proof
    that the external enumeration satisfies those obligations. -/
theorem eq48e (a : Audit m t) {h : Nat} (lower : 147 ≤ h) (upper : h ≤ 149) :
    AtMinimum m h (optimumCandidate m.ref) := by
  have hr : r4 ∈ points := by simp [points]
  have h4 : r4.dev ≤ h := lower
  exact ⟨⟨_,available a hr h4⟩, no_better a upper⟩

theorem eq48d (a : Audit m t) :
    ∃ e, AtMinimum m 148 e ∧ rmsBound unit lo ≤ e ∧ e ≤ rmsBound unit hi :=
  ⟨_,eq48e a (by decide) (by decide),(bound a).1,(bound a).2.1⟩

theorem optimal_words (a : Audit m t) {h : Nat} (low : 147 ≤ h) (high : h ≤ 149)
    (j : Joint) : (∃ x, best m h x ∧ m.run x = j) ↔
      ∃ p ∈ points, j = p.word ∧ p.dev ≤ h := by
  constructor
  · rintro ⟨x,hx,rfl⟩
    obtain ⟨y,hy,es⟩ := (eq48e a low high).1
    have z := hx.2 y hy
    rw [es] at z
    exact extract a hx.1 (Nat.le_trans z (Nat.le_of_lt (bound a).2.2)) high
  · rintro ⟨p,hp,rfl,le⟩
    obtain ⟨f,he⟩ := available a hp le
    refine ⟨representative m p,⟨f,?_⟩,a.reproduce p hp⟩
    intro y hy
    rw [he]
    exact no_better a high y hy

theorem proposition5 (a : Audit m t) :
    AtMinimum m 148 (optimumCandidate m.ref) ∧
    rmsBound unit lo ≤ optimumCandidate m.ref ∧ optimumCandidate m.ref ≤ rmsBound unit hi ∧
    (points.map Point.word).length = 6 ∧ (points.map Point.word).Nodup ∧
    ∀ j, (∃ x, best m 148 x ∧ m.run x = j) ↔ j ∈ points.map Point.word := by
  refine ⟨eq48e a (by decide) (by decide), (bound a).1, (bound a).2.1,
    by rw [List.length_map, six_unique.2], six_unique.1, ?_⟩
  intro j
  rw [optimal_words a (by decide : 147 ≤ 148) (by decide : 148 ≤ 149), List.mem_map]
  exact ⟨fun ⟨p,hp,e,_⟩ => ⟨p,hp,e.symm⟩,fun ⟨p,hp,e⟩ =>
    ⟨p,hp,e.symm,(point_comparisons p hp).1⟩⟩

/-- At 146 one may still need evidence of feasibility, and at 150 one
    needs a strict improvement. Neither endpoint is claimed optimal. -/
structure Endpoints (m : Model W) : Prop where
  at146 : ok m 146 (m.write9 567330711 6845118)
  at150 : ok m 150 (m.write9 509982197 6063015)
  improve : score m (m.write9 509982197 6063015) < rmsBound unit (2141329 * 10^21)

theorem maximal_plateau (a : Audit m t) (ends : Endpoints m) (h : Nat) :
    AtMinimum m h (optimumCandidate m.ref) ↔ 147 ≤ h ∧ h ≤ 149 := by
  constructor
  · intro opt
    obtain ⟨x,hx,he⟩ := opt.1
    constructor
    · apply Nat.le_of_not_gt
      intro hl
      have u := below147 a hl x hx
      rw [he] at u
      exact Nat.lt_asymm u (bound a).2.2
    · apply Nat.le_of_not_gt
      intro hl
      have f : ok m h (m.write9 509982197 6063015) :=
        ⟨ends.at150.1,ends.at150.2.weaken (by omega)⟩
      have lim := opt.2 _ f
      have wrong := Nat.lt_of_lt_of_le ends.improve
        (Nat.le_trans (rms_mono unit (by decide +kernel : 2141329 * 10^21 ≤ lo)) (bound a).1)
      exact Nat.not_lt_of_le lim wrong
  · exact fun z => eq48e a z.1 z.2

theorem feasible146 (a : Audit m t) (ends : Endpoints m) :
    (∃ x, ok m 146 x) ∧ (∀ x, ok m 146 x → cut < score m x) :=
  ⟨⟨_,ends.at146⟩,below147 a (by decide)⟩

end
end Npc.Result
