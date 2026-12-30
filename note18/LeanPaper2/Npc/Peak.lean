import Npc.Window

/-! Test every 2 000-step window by a sliding count. The initial count
uses 2 000 events, each shift reads one entering and one departing event.
The proof identifies this test with the prefix-count specification. -/
namespace Npc.Peak
open Npc.Window

def slide (f : Nat → Bool) (h s k : Nat) : Nat → Bool
  | 0 => decide (k ≤ h)
  | n+1 =>
    decide (k ≤ h) &&
      slide f h (s+1) (k + (if f (s+2000) then 1 else 0) - (if f s then 1 else 0)) n

theorem slide_iff (f : Nat → Bool) (h s k n : Nat)
    (ini : count f (s+2000) = count f s + k) :
    slide f h s k n = true ↔
      ∀ t, s ≤ t → t ≤ s+n → count f (t+2000) ≤ count f t + h := by
  induction n generalizing s k with
  | zero =>
    rw [slide, decide_eq_true_eq]
    constructor
    · intro hk t lo hi
      have he : t = s := by omega
      rw [he]
      omega
    · intro z
      have ht := z s (by omega) (by omega)
      omega
  | succ n ih =>
    have mono := count_mono f (show s+1 ≤ s+2000 from by omega)
    rw [count] at mono
    have new : count f (s+1+2000) = count f (s+1) +
        (k + (if f (s+2000) then 1 else 0) - (if f s then 1 else 0)) := by
      have at_s : count f (s+1) = count f s + (if f s then 1 else 0) := by rw [count]
      rw [show s+1+2000 = s+2000+1 by omega, count, at_s]
      omega
    rw [slide, Bool.and_eq_true, decide_eq_true_eq, ih _ _ new]
    constructor
    · rintro ⟨hk, hw⟩ t lo hi
      by_cases e : t = s
      · rw [e]
        omega
      · exact hw t (by omega) (by omega)
    · intro z
      have ht := z s (by omega) (by omega)
      exact ⟨by omega, fun t lo hi => z t (by omega) (by omega)⟩

def passesGate (w h g : Nat) : Bool :=
  slide (hit w g) h 0 (count (hit w g) 2000) 2000

theorem passesGate_iff (w h g : Nat) :
    passesGate w h g = true ↔
      ∀ s, s ≤ 2000 → count (hit w g) (s+2000) ≤ count (hit w g) s + h := by
  unfold passesGate
  rw [slide_iff _ _ _ _ _ (by rw [Nat.zero_add]; exact (Nat.zero_add _).symm)]
  simp

def passes (w h : Nat) : Bool := (List.range 12).all (passesGate w h)

theorem passes_iff (w h : Nat) : passes w h = true ↔ EachLimit w h := by
  simp only [passes, List.all_eq_true, List.mem_range, passesGate_iff, EachLimit]

theorem from12 {w h : Nat}
    (g0 : passesGate w h 0 = true)
    (g1 : passesGate w h 1 = true)
    (g2 : passesGate w h 2 = true)
    (g3 : passesGate w h 3 = true)
    (g4 : passesGate w h 4 = true)
    (g5 : passesGate w h 5 = true)
    (g6 : passesGate w h 6 = true)
    (g7 : passesGate w h 7 = true)
    (g8 : passesGate w h 8 = true)
    (g9 : passesGate w h 9 = true)
    (g10 : passesGate w h 10 = true)
    (g11 : passesGate w h 11 = true)
    : EachLimit w h := by
  intro g hg
  apply (passesGate_iff _ _ _).mp
  have casesG : g = 0 ∨ g = 1 ∨ g = 2 ∨ g = 3 ∨ g = 4 ∨ g = 5 ∨ g = 6 ∨ g = 7 ∨ g = 8 ∨ g = 9 ∨ g = 10 ∨ g = 11 := by omega
  rcases casesG with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact g0
  · exact g1
  · exact g2
  · exact g3
  · exact g4
  · exact g5
  · exact g6
  · exact g7
  · exact g8
  · exact g9
  · exact g10
  · exact g11

end Npc.Peak
