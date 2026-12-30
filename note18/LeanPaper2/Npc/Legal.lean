import Npc.Circuit

/-! Kernel checks of every command in the seven distinct packed strings.
These validate both the 27-symbol alphabet and adjacency, starting with
the physical latch at ID 22. They are independent of the choice of weights. -/
namespace Npc.Legal
open Npc.Data Npc.Circuit

def near (a b : Scale.Command) (j : Scale.Phase) : Bool :=
  decide ((a j).val ≤ (b j).val + 1) && decide ((b j).val ≤ (a j).val + 1)

theorem near_iff (a b : Scale.Command) :
    (near a b 0 && near a b 1 && near a b 2) = true ↔ adjacent a b := by
  simp only [near, Bool.and_eq_true, decide_eq_true_eq]
  constructor
  · rintro ⟨⟨u,v⟩,w⟩ j
    have h : j = 0 ∨ j = 1 ∨ j = 2 := by
      have hj : j.val < 3 := j.isLt
      have e : j.val = 0 ∨ j.val = 1 ∨ j.val = 2 := by omega
      rcases e with e | e | e
      · exact Or.inl (Fin.ext e)
      · exact Or.inr (Or.inl (Fin.ext e))
      · exact Or.inr (Or.inr (Fin.ext e))
    rcases h with rfl | rfl | rfl
    · exact u
    · exact v
    · exact w
  · intro z
    exact ⟨⟨z 0, z 1⟩, z 2⟩

def tick (w t : Nat) : Bool :=
  let a := applied w t
  let b := applied w (t+1)
  decide (Window.cmd w t < 27) && (near a b 0 && near a b 1 && near a b 2)

def check (w : Nat) : Nat → Bool
  | 0 => true
  | n+1 => tick w n && check w n

theorem check_iff (w n : Nat) :
    check w n = true ↔
      ∀ t, t < n → Window.cmd w t < 27 ∧ adjacent (applied w t) (applied w (t+1)) := by
  induction n with
  | zero => simp [check]
  | succ n ih =>
    simp only [check, tick, Bool.and_eq_true, decide_eq_true_eq, ih]
    have h := near_iff (applied w n) (applied w (n+1))
    simp only [Bool.and_eq_true] at h
    rw [h]
    constructor
    · rintro ⟨u,v⟩ t ht
      by_cases he : t = n
      · exact he.symm ▸ u
      · exact v t (by omega)
    · intro z
      exact ⟨z n (by omega), fun t ht => z t (by omega)⟩

theorem legal_iff (w : Nat) : check w 4000 = true ↔ legal w := check_iff w 4000

set_option maxRecDepth 16384
set_option maxHeartbeats 8000000

theorem ok0 : legal word0 := (legal_iff _).mp (by decide +kernel)
theorem ok1 : legal word1 := (legal_iff _).mp (by decide +kernel)
theorem ok2 : legal word2 := (legal_iff _).mp (by decide +kernel)
theorem ok3 : legal word3 := (legal_iff _).mp (by decide +kernel)
theorem ok4 : legal word4 := (legal_iff _).mp (by decide +kernel)
theorem ok5 : legal word5 := (legal_iff _).mp (by decide +kernel)
theorem ok6 : legal word6 := (legal_iff _).mp (by decide +kernel)

theorem all_legal : ∀ p ∈ Npc.Data.points, ∀ s, Npc.Circuit.legal (Npc.Circuit.word p.word s) := by
  intro p h s
  simp only [points, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with h|h|h|h|h|h <;> subst p <;> cases s <;>
    simp only [word, r0, r1, r2, r3, r4, r5, ok0, ok1, ok2, ok3, ok4, ok5, ok6]

end Npc.Legal
