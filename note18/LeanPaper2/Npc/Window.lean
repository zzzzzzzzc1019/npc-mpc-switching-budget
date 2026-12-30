import Std

/- Kernel-level lower witnesses for sliding-window violations. Command 0
is compared to latched ID 22. The 4000 digits are stored little endian
in radix 32. A burst is evidence about one device and one window only. -/
namespace Npc.Window

def cmd (packed t : Nat) := (packed >>> (5*t)) % 32

def gate (g a : Nat) : Bool :=
  let i := if g < 4 then 9 else if g < 8 then 3 else 1
  let u := a / i % 3
  match g % 4 with
  | 0 => u == 2
  | 1 => u != 0
  | 2 => u != 2
  | _ => u == 0

def hit (packed g t : Nat) : Bool :=
  gate g (cmd packed t) && !(gate g (if t == 0 then 22 else cmd packed (t-1)))

def count (f : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n+1 => count f n + if f n then 1 else 0

def EachLimit (w h : Nat) : Prop :=
  ∀ g, g < 12 → ∀ s, s ≤ 2000 →
    count (hit w g) (s+2000) ≤ count (hit w g) s + h

structure Burst where
  g : Nat
  first : Nat
  ticks : List Nat

def ordered (s e : Nat) : List Nat → Bool
  | [] => decide (s ≤ e)
  | t::l => decide (s ≤ t) && ordered (t+1) e l

def Burst.valid (b : Burst) : Bool :=
  decide (b.g < 12 ∧ b.first ≤ 2000 ∧ b.ticks.length = 150) &&
    ordered b.first (b.first+2000) b.ticks

theorem count_mono (f : Nat → Bool) {s t : Nat} (h : s ≤ t) :
    count f s ≤ count f t := by
  induction h with
  | refl => exact Nat.le_refl _
  | step _ ih => exact Nat.le_trans ih (Nat.le_add_right _ _)

theorem many {s e : Nat} {l : List Nat} {f : Nat → Bool}
    (ht : ordered s e l = true) (ok : l.all f = true) :
    count f s + l.length ≤ count f e := by
  induction l generalizing s with
  | nil =>
    have le : s ≤ e := by simpa [ordered] using ht
    exact count_mono f le
  | cons t l ih =>
    simp only [ordered, Bool.and_eq_true, decide_eq_true_eq] at ht
    simp only [List.all_cons, Bool.and_eq_true] at ok
    have step := ih ht.2 ok.2
    rw [count, ok.1, if_pos rfl] at step
    have before := count_mono f ht.1
    simp only [List.length_cons]
    omega

theorem overflow {w : Nat} {b : Burst} (valid : b.valid = true)
    (events : b.ticks.all (hit w b.g) = true) : ¬ EachLimit w 149 := by
  simp only [Burst.valid, Bool.and_eq_true, decide_eq_true_eq] at valid
  intro ok
  have a := many valid.2 events
  have c := ok b.g valid.1.1 b.first valid.1.2.1
  rw [valid.1.2.2] at a
  omega

theorem weaken {w h k : Nat} (hw : EachLimit w h) (le : h ≤ k) : EachLimit w k :=
  fun g hg s hs => Nat.le_trans (hw g hg s hs) (Nat.add_le_add_left le _)

end Npc.Window
