import Std

/-!
## Fixed-ratio tables, §4.4 and §5.6

The lower proof uses separated test voltages. An entry may serve any number
of disconnected intervals. The upper proof uses adjoining segments. Only the
endpoints have common integer denominators. The family X can be continuous.

The horizontal-span bounds, attainable horizontal segments, voltage safety
and their link to the actual circuit are INPUTS of the conditional theorems.
No floating-point arithmetic, imported optimal values or simulation in Lean.
-/

namespace Npc.Atlas

universe u v
variable {X : Type u} {P : Type v}

def Covers (target : X → Prop) (serves : P → X → Prop) (entries : List P) : Prop :=
  ∀ x, target x → ∃ p ∈ entries, serves p x

def Minimum (target : X → Prop) (serves : P → X → Prop) (n : Nat) : Prop :=
  (∀ entries, Covers target serves entries → n ≤ entries.length) ∧
  (∃ entries, entries.length = n ∧ Covers target serves entries)

/-- Every table must reserve a distinct entry for each separated test point.
    No restriction on connectedness or on the shape of an entry's service set. -/
theorem lower {target : X → Prop} {serves : P → X → Prop} (n : Nat)
    (test : Nat → X)
    (inside : ∀ i, i < n → target (test i))
    (sep : ∀ p i j, i < j → j < n → serves p (test i) → serves p (test j) → False)
    (entries : List P) (cover : Covers target serves entries) : n ≤ entries.length := by
  classical
  have h : ∀ i, i < n → ∃ p ∈ entries, serves p (test i) :=
    fun i hi => cover _ (inside i hi)
  clear cover inside
  induction n generalizing entries with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    obtain ⟨p,hp,hpn⟩ := h n (Nat.lt_succ_self n)
    have a := ih (fun q i j hij hj => sep q i j hij (by omega)) (entries.erase p)
    have b : n ≤ (entries.erase p).length := by
      apply a
      intro i hi
      obtain ⟨q,hq,hi'⟩ := h i (by omega)
      have diff : q ≠ p := by
        intro eq
        subst q
        exact sep p i n hi (by omega) hi' hpn
      exact ⟨q, (List.mem_erase_of_ne diff).mpr hq, hi'⟩
    rw [List.length_erase_of_mem hp] at b
    have pos := List.length_pos_of_mem hp
    omega

/-- 'atMost x k' means voltage of x is at most k divided by the common scale.
    The first segment includes its left endpoint. Later ones may be open there. -/
def Block (target : X → Prop) (serves : P → X → Prop) (atMost : X → Nat → Prop)
    (base left right : Nat) : Prop :=
  ∃ p, ∀ x, target x → (left = base ∨ ¬ atMost x left) → atMost x right → serves p x

theorem upper {target : X → Prop} {serves : P → X → Prop} (atMost : X → Nat → Prop)
    (path : Nat → Nat) (n : Nat) (pos : 0 < n)
    (localCover : ∀ i, i < n → Block target serves atMost (path 0) (path i) (path (i+1)))
    (stop : ∀ x, target x → atMost x (path n)) :
    ∃ entries, entries.length = n ∧ Covers target serves entries := by
  classical
  suffices h : ∃ ps : List P, ps.length = n ∧
      ∀ x, target x → atMost x (path n) → ∃ p ∈ ps, serves p x by
    obtain ⟨ps,hp,t⟩ := h
    exact ⟨ps,hp,fun x hx => t x hx (stop x hx)⟩
  clear stop
  induction n with
  | zero => omega
  | succ n ih =>
    obtain ⟨p,hp⟩ := localCover n (Nat.lt_succ_self n)
    by_cases hz : n = 0
    · subst n
      exact ⟨[p],rfl,fun x hx hu => ⟨p, by simp, hp x hx (Or.inl rfl) hu⟩⟩
    obtain ⟨ps,len,hps⟩ := ih (by omega) (fun i hi => localCover i (by omega))
    refine ⟨p::ps,by simp [len],?_⟩
    intro x hx hu
    by_cases hm : atMost x (path n)
    · obtain ⟨q,hq,ok⟩ := hps x hx hm
      exact ⟨q, List.mem_cons_of_mem p hq, ok⟩
    · exact ⟨p, by simp, hp x hx (Or.inr hm) hu⟩

/- Arithmetic of the printed decimal endpoints, all in their exact rational
   interpretation. D is a one-step denominator. Voltages use the scale D^262. -/
def D : Nat := 100000000000000
def aA : Nat := 100032959044345
def bA : Nat := 100032959044366
def aB : Nat := 100048000000000
def bB : Nat := 100048909758167
def rA : Nat := 100032960000000
def rB : Nat := 100048910000000
def vB : Nat := 7963621681275
def v8 : Nat := 8000000000000

theorem eq45 :
    bA^261 * 100 < 109 * D^261 ∧ 109 * D^262 < aA^262 * 100 := by decide +kernel

theorem segments :
    aA^2 * 5047528103935692 < 5050855886300243 * D^2 ∧
    aB^2 * 560781 < 561320 * D^2 := by decide +kernel

theorem eq52_endpoints :
    bA < bB ∧ bB^9 * vB < v8 * D^9 ∧ v8 * D^10 < bB^10 * vB ∧
    bB^9 * bA^248 * 1000000000 < 1089943397 * D^257 ∧
    v8 * bA^247 * 1000000000 < 1089755204 * vB * D^247 ∧
    109021 * D^258 < 100000 * aB^9 * aA^249 := by decide +kernel

/-- For every allocation of 257 entries, at least one of the two terms in
    the minimum in (52) is strictly below 1.09, after clearing denominators. -/
theorem eq52_all (m : Nat) (_hm : m ≤ 257) :
    bB^m * bA^(257-m) * 100 < 109 * D^257 ∨
    v8 * bA^(257-m) * 100 < 109 * vB * D^(257-m) := by
  by_cases early : m ≤ 9
  · left
    have bound : bB^m * bA^(257-m) ≤ bB^9 * bA^248 := by
      calc
        _ = bB^m * bA^(9-m) * bA^248 := by
          rw [show 257-m = 9-m+248 by omega, Nat.pow_add, Nat.mul_assoc]
        _ ≤ bB^m * bB^(9-m) * bA^248 := Nat.mul_le_mul_right _
             (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (Nat.le_of_lt eq52_endpoints.1) _))
        _ = bB^9 * bA^248 := by rw [← Nat.pow_add, Nat.add_sub_of_le early]
    exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_right 100 bound) (by decide +kernel)
  · right
    let n := 257 - m
    let k := 247 - n
    have e : n + k = 247 := by unfold k n; omega
    change v8 * bA^n * 100 < 109 * vB * D^n
    apply Nat.lt_of_mul_lt_mul_right (a := D^k)
    calc
      _ ≤ v8 * bA^n * 100 * bA^k :=
        Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by decide : D ≤ bA) _)
      _ = v8 * bA^247 * 100 := by
        rw [Nat.mul_right_comm _ 100, Nat.mul_assoc v8, ← Nat.pow_add, e]
      _ < 109 * vB * D^247 := by decide +kernel
      _ = _ := by rw [Nat.mul_assoc (109*vB), ← Nat.pow_add, e]

/-- Sufficient *upper* voltage certificate for the proposed first nine segments.
    The assumption 7.963622 V is not inferred from the lower bound vB. -/
theorem voltage_if {p : Nat} (hp : p ≤ 7963622000000) :
    aB^9 * p < 7998091000000 * D^9 :=
  Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ hp) (by decide +kernel)

/-- Upper endpoint recorded for the five B histories, in units of 10^-12 V.
    This verifies the arithmetic consequence only. -/
theorem voltage_pair : aB^9 * 7963621681276 < 7998091000000 * D^9 :=
  voltage_if (by decide)

def S : Nat := D^262
def V : Nat := 109 * 1000000000000 * D^261
theorem scaling : 100 * V = 109 * S := by decide +kernel

/-- Use multiplier p/D for the first m steps, then q/D. -/
def walk (m p q i : Nat) := p^(min i m) * q^(i-m) * D^(262-i)

theorem start (m p q : Nat) : walk m p q 0 = S := by
  simp [walk,S]

theorem step {i : Nat} (hi : i < 262) (m p q : Nat) :
    walk m p q (i+1) * D = walk m p q i * (if i < m then p else q) := by
  have hh : 262-i = (262-(i+1))+1 := by omega
  unfold walk
  by_cases z : i < m
  · rw [if_pos z, Nat.min_eq_left (by omega : i+1 ≤ m), Nat.min_eq_left (by omega : i ≤ m),
        Nat.sub_eq_zero_of_le (by omega : i+1 ≤ m), Nat.sub_eq_zero_of_le (by omega : i ≤ m),
        hh, Nat.pow_succ D, Nat.pow_succ p]
    ac_rfl
  · rw [if_neg z, Nat.min_eq_right (by omega : m ≤ i+1), Nat.min_eq_right (by omega : m ≤ i),
        show i+1-m = i-m+1 by omega, hh, Nat.pow_succ D, Nat.pow_succ q]
    ac_rfl

theorem mono {m p q i j : Nat} (hp : D ≤ p) (hq : D ≤ q)
    (h : i ≤ j) (hj : j ≤ 262) : walk m p q i ≤ walk m p q j := by
  induction h with
  | refl => exact Nat.le_refl _
  | @step j h ih =>
    apply Nat.le_trans (ih (by omega))
    apply Nat.le_of_mul_le_mul_right _ (by decide : 0 < D)
    rw [step (by omega)]
    exact Nat.mul_le_mul_left _ (by split <;> assumption)

theorem separated {m p q i j b : Nat}
    (hp : D ≤ p) (hq : D ≤ q) (h : i < j) (hj : j ≤ 262)
    (lt : b < if i < m then p else q) :
    walk m p q i * b < walk m p q j * D := by
  have hs : S ≤ walk m p q i := by
    rw [← start m p q]
    exact mono hp hq (Nat.zero_le i) (by omega)
  have hs' := Nat.lt_of_lt_of_le (by decide +kernel : 0 < S) hs
  exact Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left lt hs')
    (by rw [← step (by omega : i < 262)]
        exact Nat.mul_le_mul_right D (mono hp hq h hj))

/-- A family can have additional continuous parameters. For the lower bound
    it suffices that each rational voltage has *one* representative. In the
    upper bound a supplied entry must work for every target in the block.
    The scale S applies only to sample indices and cut locations. -/
structure Family (X : Type u) (P : Type v) where
  target : X → Prop
  serves : P → X → Prop
  atMost : X → Nat → Prop
  sample : Nat → X
  inside : ∀ i, S ≤ i → i ≤ V → target (sample i)
  bounded : ∀ e, V ≤ e → ∀ x, target x → atMost x e

namespace Family

variable (f : Family X P)

/-- Same-height diameter premise implied by (42) for class A. -/
def SpanA : Prop :=
  ∀ p i j, S ≤ i → i ≤ j → j ≤ V →
    f.serves p (f.sample i) → f.serves p (f.sample j) → j * D ≤ i * bA

/-- Alternative classes in (52). A B-entry cannot serve above 8 / 7.963621681275. -/
def SpanAB : Prop :=
  ∀ p i j, S ≤ i → i ≤ j → j ≤ V →
    f.serves p (f.sample i) → f.serves p (f.sample j) →
    j * D ≤ i * bA ∨ (j * D ≤ i * bB ∧ j * vB ≤ S * v8)

/-- Existence of the prescribed common segment and its safety under scaling
    are external. This is the resulting local coverage contract from (46). -/
def SupplyA : Prop :=
  ∀ i j, S ≤ i → i ≤ j → j * D ≤ i * aA → Block f.target f.serves f.atMost S i j

def SupplyB : Prop :=
  ∀ i j, S ≤ i → i ≤ j → j * D ≤ i * aB → j ≤ walk 9 aB aA 9 →
    Block f.target f.serves f.atMost S i j

/-- Convert separated integer ticks to a lower bound on table length. -/
theorem ticks (m p q n : Nat) (hp : D ≤ p) (hq : D ≤ q) (hn : n ≤ 262)
    (last : walk m p q (n-1) ≤ V)
    (sep : ∀ k i j, i < j → j < n →
      S ≤ walk m p q i → walk m p q i ≤ walk m p q j → walk m p q j ≤ V →
      f.serves k (f.sample (walk m p q i)) → f.serves k (f.sample (walk m p q j)) → False)
    (t : List P) (h : Covers f.target f.serves t) : n ≤ t.length := by
  have left (i : Nat) (hi : i < n) : S ≤ walk m p q i := by
    rw [← start m p q]
    exact mono hp hq (Nat.zero_le i) (by omega)
  have right (i : Nat) (hi : i < n) : walk m p q i ≤ V :=
    Nat.le_trans (mono hp hq (by omega : i ≤ n-1) (by omega)) last
  apply lower n (fun i => f.sample (walk m p q i)) _ _ t h
  · exact fun i hi => f.inside _ (left i hi) (right i hi)
  · exact fun k i j hij hj => sep k i j hij hj (left i (by omega))
      (mono hp hq (by omega) (by omega)) (right j hj)

/-- 262 samples separated by the slightly larger multiplier 1.0003296. -/
theorem lower262 (diam : f.SpanA) :
    ∀ t, Covers f.target f.serves t → 262 ≤ t.length := by
  have h : D ≤ rA := by decide
  apply f.ticks 0 rA rA 262 h h (by decide) (by decide +kernel)
  intro k i j hij hj hl hm hu hi hj'
  have lt : bA < (if i < 0 then rA else rA) := by split <;> decide
  exact Nat.not_le_of_lt (separated h h hij (by omega) lt) (diam k _ _ hl hm hu hi hj')

/-- The first nine gaps use 1.0004891. From the eleventh sample on, class B
    is unavailable, so the remaining gaps need exceed only bA. -/
theorem lower258 (diam : f.SpanAB) :
    ∀ t, Covers f.target f.serves t → 258 ≤ t.length := by
  have h : D ≤ rA := by decide
  have g : D ≤ rB := by decide
  apply f.ticks 9 rB rA 258 g h (by decide) (by decide +kernel)
  intro k i j hij hj hl hm hu hi hj'
  rcases diam k _ _ hl hm hu hi hj' with a | ⟨b,d⟩
  · have lt : bA < (if i < 9 then rB else rA) := by split <;> decide
    exact Nat.not_le_of_lt (separated g h hij (by omega) lt) a
  · by_cases early : i < 9
    · have lt : bB < (if i < 9 then rB else rA) := by rw [if_pos early]; decide
      exact Nat.not_le_of_lt (separated g h hij (by omega) lt) b
    · have beyond : S * v8 < walk 9 rB rA 10 * vB := by decide +kernel
      have hjj : walk 9 rB rA 10 ≤ walk 9 rB rA j := mono g h (by omega) (by omega)
      exact Nat.not_le_of_lt (Nat.lt_of_lt_of_le beyond (Nat.mul_le_mul_right _ hjj)) d

/-- A constructive walk of n entries. A B-block can only be used in the
    first nine steps. When m = 0 the B hypothesis is vacuous. -/
theorem chain (a : f.SupplyA) (m n : Nat) (hm : m ≤ 9)
    (b : 0 < m → f.SupplyB) (positive : 0 < n) (hn : n ≤ 262)
    (finalStep : V ≤ walk m aB aA n) :
    ∃ t, t.length = n ∧ Covers f.target f.serves t := by
  have h : D ≤ aA := by decide
  have g : D ≤ aB := by decide
  apply upper f.atMost (walk m aB aA) n positive _ (f.bounded _ finalStep)
  intro i hi
  have ha : S ≤ walk m aB aA i := by
    rw [← start m aB aA]
    exact mono g h (Nat.zero_le i) (by omega)
  have hb : walk m aB aA i ≤ walk m aB aA (i+1) :=
    mono g h (by omega) (by omega)
  have hc := step (by omega : i < 262) m aB aA
  rw [start]
  by_cases u : i < m
  · rw [if_pos u] at hc
    apply b (by omega) _ _ ha hb (Nat.le_of_eq hc)
    unfold walk
    rw [Nat.min_eq_left (by omega : i+1 ≤ m), Nat.sub_eq_zero_of_le (by omega : i+1 ≤ m)]
    have hb' : walk 9 aB aA (i+1) ≤ walk 9 aB aA 9 := mono g h (by omega) (by decide)
    unfold walk at hb'
    rw [Nat.min_eq_left (by omega : i+1 ≤ 9), Nat.sub_eq_zero_of_le (by omega : i+1 ≤ 9)] at hb'
    exact hb'
  · rw [if_neg u] at hc
    exact a _ _ ha hb (Nat.le_of_eq hc)

theorem minimum262 (diam : f.SpanA) (a : f.SupplyA) :
    Minimum f.target f.serves 262 :=
  ⟨f.lower262 diam, f.chain a 0 262 (by decide) (fun h => by omega)
    (by decide) (by decide) (by decide +kernel)⟩

theorem minimum258 (diam : f.SpanAB) (a : f.SupplyA) (b : f.SupplyB) :
    Minimum f.target f.serves 258 :=
  ⟨f.lower258 diam, f.chain a 9 258 (by decide) (fun _ => b)
    (by decide) (by decide) (by decide +kernel)⟩

end Family
end Npc.Atlas
