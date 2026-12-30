import Std
import Npc.Points

/-!
Runtime cross-check in Lean, NOT a proof checked by the kernel.
Run from the package root after lake build Npc.Points:
  lake env lean --run scripts/ReplayPhysical.lean
The only runtime input is the prescribed 4002-row reference table.
The script never reads search-tree output or any simulation state.
For each weight it selects a command from scratch by interval separation,
then compares the resulting command to the recorded digit, if supplied.
-/
namespace Npc.ReplayPhysical

def T : Int := 10^45

structure Box where
  l : Int
  u : Int
  deriving Inhabited

def exactBox (r : Int) : Box := ⟨r,r⟩
def Box.plus (a b : Box) : Box := ⟨a.l + b.l, a.u + b.u⟩
def Box.square (a : Box) (r : Int := 0) : Box :=
  let l := a.l - r
  let u := a.u - r
  let x := l*l
  let y := u*u
  ⟨if l ≤ 0 && 0 ≤ u then 0 else min x y, max x y⟩

structure Triple (α : Type) where
  a : α
  b : α
  c : α
  deriving Inhabited

abbrev Row := Triple Int

def readRows : IO (Array Row) := do
  let txt ← IO.FS.readFile "data/direct/ref.dat"
  let mut arr := #[]
  for line in txt.splitOn "\n" do
    let fields := (line.split Char.isWhitespace).filter (!·.isEmpty)
    if fields.isEmpty then continue
    let some [a,b,c] := fields.mapM String.toInt? |
      throw (IO.userError s!"Invalid reference row {arr.size}")
    unless a+b+c == 0 && a.natAbs < 8200000000 && b.natAbs < 8200000000 &&
        c.natAbs < 8200000000 do
      throw (IO.userError s!"Reference outside prescribed range at row {arr.size}")
    let z : Int := 10^37
    arr := arr.push (⟨a*z,b*z,c*z⟩ : Row)
  unless arr.size == 4002 do throw (IO.userError "Wrong reference length")
  return arr

structure Term where
  b : Int
  c : Int
  zero : Bool
  deriving Inhabited

def coeffs (id : Nat) : Triple Term :=
  let x := Int.ofNat (id/9) - 1
  let y := Int.ofNat (id/3%3) - 1
  let z := Int.ofNat (id%3) - 1
  let t := x+y+z
  let u := Int.ofNat (x.natAbs + y.natAbs + z.natAbs)
  let mk := fun i : Int => (⟨90000*T*(t-3*i), 5*(u-3*Int.ofNat i.natAbs), i == 0⟩ : Term)
  ⟨mk x, mk y, mk z⟩

structure Move where
  id : Nat
  coef : Triple Term
  on : Array Nat
  deriving Inhabited

/-- From a legal digit pair, an upward step switches on gate 2 or 1,
    and a downward step gate 4 or 3. -/
def successors (prev : Nat) : Array Move := Id.run do
  let mut out := #[]
  for q in [:27] do
    let mut on := #[]
    let mut ok := true
    let mut base := 0
    for k in #[9,3,1] do
      let a := prev / k % 3
      let b := q / k % 3
      if a+1 < b || b+1 < a then ok := false
      if a < b then on := on.push (base + (if b == 1 then 1 else 0))
      if a > b then on := on.push (base + (if b == 0 then 3 else 2))
      base := base + 4
    if ok then out := out.push (⟨q,coeffs q,on⟩ : Move)
  return out

def table := (Array.range 27).map successors
def allCoeffs := (Array.range 27).map coeffs

structure State where
  a : Box
  b : Box
  c : Box
  d : Box
  deriving Inhabited

/-- Lean Int division is Euclidean. For positive n, -((-x)/n) rounds up. -/
def amp (n : Int) (i : Box) (d : Box) (r : Int) (t : Term) : Box :=
  let f := 3000*r+t.b
  let p := t.c*d.l
  let q := t.c*d.u
  ⟨(i.l*(n-3)+f+min p q)/n, -((-(i.u*(n-3)+f+max p q))/n)⟩

def advance (x : State) (r : Row) (h : Int) (a : Triple Term) : State :=
  let n := 4134*h
  let z : Box := ⟨0,0⟩
  let i := if a.a.zero && a.b.zero && a.c.zero then z else
    ((if a.a.zero then x.a else z).plus (if a.b.zero then x.b else z)).plus
      (if a.c.zero then x.c else z)
  ⟨amp n x.a x.d r.a a.a, amp n x.b x.d r.b a.b, amp n x.c x.d r.c a.c,
    ⟨x.d.l + (-i.u)/44, x.d.u - i.l/44⟩⟩

def tracking (x : State) (r : Row) : Box :=
  ((x.a.square r.a).plus (x.b.square r.b)).plus (x.c.square r.c)

structure Candidate where
  step : Move
  lo : Int
  hi : Int
  deriving Inhabited

structure Stats where
  lower : Nat
  upper : Nat
  volt : Nat
  total : Nat
  dev : Nat
  comparisons : Nat

def rootFloor (a : Nat) : Nat := Id.run do
  let mut l := 0
  let mut u := a+1
  for _ in [:a.log2+2] do
    if l+1 ≥ u then break
    let m := (l+u)/2
    if m*m ≤ a then l := m else u := m
  return l

def rmsFloor (e : Int) : IO Nat := do
  let y := e.toNat
  let den := 6000 * 10^36
  let r := rootFloor (y / den)
  unless e ≥ 0 && r*r*den ≤ y && y < (r+1)*(r+1)*den do
    throw (IO.userError "Invalid RMS enclosure")
  return r

def simulate (rows : Array Row) (v9 w9 h : Nat) (word : Option Nat) : IO Stats := do
  let r := rows[0]!
  let mut x : State := ⟨exactBox r.a, exactBox r.b, exactBox r.c, exactBox 0⟩
  let mut prev := 22
  let a : Int := 6 * 10^9
  let b : Int := 6 * Int.ofNat v9
  let c : Int := 10000 * Int.ofNat w9 * T*T
  let mut energy : Box := ⟨0,0⟩
  let mut voltage := 0
  let mut comparisons := 0
  let mut counts : Array Nat := Array.replicate 12 0
  let mut history : Array (Array Nat) := Array.mkEmpty 4000
  let mut total := 0
  let mut peak := 0
  let mut dev := 0
  for k in [:4000] do
    let pred := advance x rows[k]! 10 allCoeffs[prev]!
    let mut candidates : Array Candidate := Array.mkEmpty 27
    let mut best := 0
    for move in table[prev]! do
      let future := advance pred rows[k+1]! 10 move.coef
      let loss := tracking future rows[k+2]!
      let d := future.d.square
      let m := c * Int.ofNat move.on.size
      let lo := a*loss.l + b*d.l + m
      let hi := a*loss.u + b*d.u + m
      if hi < lo then throw (IO.userError "Reversed score interval")
      if candidates.isEmpty || hi < candidates[best]!.hi then best := candidates.size
      candidates := candidates.push ⟨move,lo,hi⟩
    let winner := candidates[best]!
    let q := winner.step.id
    for rival in candidates do
      if rival.step.id == q then continue
      comparisons := comparisons + 1
      -- No tie resolution is assumed. Stop on any overlap.
      unless winner.hi < rival.lo do
        throw (IO.userError s!"Undecided comparison h={h} k={k} {q} vs {rival.step.id}")
    if let some stored := word then
      unless (stored >>> (5*k)) % 32 == q do
        throw (IO.userError s!"Command mismatch h={h} k={k} calculated={q}")
    if k ≥ 2000 then
      for g in history[k-2000]! do
        let n := counts[g]!
        if n == 0 then throw (IO.userError "Invalid turn-on counter")
        counts := counts.set! g (n-1)
        total := total-1
    history := history.push winner.step.on
    for g in winner.step.on do
      let n := counts[g]!
      counts := counts.set! g (n+1)
      total := total+1
    if k ≥ 1999 then
      peak := max peak total
      dev := counts.foldl max dev
    -- At k apply the previous latch. The scored response is that of k+2.
    x := advance x rows[k]! h allCoeffs[prev]!
    prev := q
    let actual := advance x rows[k+1]! h winner.step.coef
    voltage := max voltage (max actual.d.l.natAbs actual.d.u.natAbs)
    if k ≥ 2000 then energy := energy.plus (tracking actual rows[k+2]!)
  if let some stored := word then
    unless stored >>> 20000 == 0 do throw (IO.userError "Excess command digits")
  unless energy.l ≤ energy.u do throw (IO.userError "Reversed energy interval")
  let lo ← rmsFloor energy.l
  let hi ← rmsFloor energy.u
  return ⟨lo,hi+1,voltage / 10^21 + 1,peak,dev,comparisons⟩

def runCase (rows : Array Row) (label : String) (v w : Nat)
    (archive : Option Data.Point) (total dev volt24 hi7 : Nat) : IO Nat := do
  let t ← IO.monoMsNow
  let lo ← simulate rows v w 7 (archive.map (·.word.low))
  let hi ← simulate rows v w 13 (archive.map (·.word.high))
  let nom ← simulate rows v w 10 (archive.map (·.word.nom))
  let d := max lo.volt (max hi.volt nom.volt)
  let m := max lo.total (max hi.total nom.total)
  let g := max lo.dev (max hi.dev nom.dev)
  let n := lo.comparisons + hi.comparisons + nom.comparisons
  unless d == volt24 && m == total && g == dev && lo.upper == hi7 do
    throw (IO.userError s!"Unexpected {label}: d={d} total={m} dev={g} hi7={lo.upper}")
  unless d ≤ 8*10^24 && m ≤ 1777 && max hi.upper nom.upper < lo.lower do
    throw (IO.userError s!"Feasibility or worst case failed for {label}")
  if let some p := archive then
    unless lo.lower == p.lo7 && hi.upper == p.hi13 && nom.upper == p.hi10 do
      throw (IO.userError s!"RMS record mismatch {label}")
  IO.println s!"PASS {label} v9={v} w9={w} comparisons={n} peak={m} single={g} volt24={d} R7_27=[{lo.lower},{lo.upper}] ms={(← IO.monoMsNow)-t}"
  (← IO.getStdout).flush
  return n

def run : IO Unit := do
  let t ← IO.monoMsNow
  let rows ← readRows
  let mut n := 0
  let mut idx := 0
  for p in Data.points do
    let m ← runCase rows s!"r{idx}" p.v p.w (some p) p.total p.dev p.volt24 p.hi7
    idx := idx+1
    n := n+m
  unless idx == 6 && n == 856464 do throw (IO.userError "Incomplete six-witness replay")
  IO.println s!"PASS six witness points: {n} strict comparisons, 72000 command digits matched"
  let a ← runCase rows "limit146" 567330711 6845118 none 1711 145
    7987585145422730892939160 2182992805141935306024172148
  let b ← runCase rows "limit147" 465693000 6199000 none 1747 147
    7913179823339573135512673 2159365559697741293274750054
  let c ← runCase rows "limit150" 509982197 6063015 none 1764 150
    7739147793441355915313355 2141328975539545692262282998
  IO.println s!"PASS all nine points: {n+a+b+c} strict comparisons, {(← IO.monoMsNow)-t} ms"

end Npc.ReplayPhysical

def main : IO Unit := Npc.ReplayPhysical.run
