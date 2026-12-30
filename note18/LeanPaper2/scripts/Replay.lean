import Std

/-!
Standalone Lean 4 IO audit of the 773 terminal paths, not a kernel proof.

From the project directory:
  lean --run scripts/Replay.lean
or supply the path to the six original .map / .seq files as an argument.

Stages 7, 13, 10 refer to inductance ratios 0.7, 1.3, 1.0, in search order.
This program does not read any of the Python result tables. It checks gate
events, not optimality of the commands or completeness of the preceding tree.
-/

namespace Npc.Replay

def horizon : Nat := 4000
def window : Nat := 2000
def latch : Nat := 22

structure Stage where
  parent : Array Nat
  sequences : ByteArray

def loadStage (folder : System.FilePath) (label rows parents : Nat) : IO Stage := do
  let stem := "near" ++ toString label
  let links ← IO.FS.readFile (folder / (stem ++ ".map"))
  let sequences ← IO.FS.readBinFile (folder / (stem ++ ".seq"))
  let mut parent := #[]
  for s in links.split Char.isWhitespace do
    if !s.isEmpty then
      let some j := s.toNat? | throw (IO.userError s!"Bad integer in {stem}.map")
      unless j < parents do throw (IO.userError s!"Parent outside {stem} range")
      parent := parent.push j
  unless parent.size == rows && sequences.size == rows * horizon do
    throw (IO.userError s!"Shape mismatch at {stem}: {parent.size} links, {sequences.size} bytes")
  return ⟨parent, sequences⟩

def Stage.trace (s : Stage) (row : Nat) : Array UInt8 :=
  (s.sequences.extract (row*horizon) ((row+1)*horizon)).data

/-- Four gates from top to bottom: negative, zero and positive pole levels. -/
def poles : Array (Array Bool) :=
  #[#[false,false,true,true], #[false,true,true,false], #[true,true,false,false]]

def moves : Array (Option (Array Nat)) := Id.run do
  let mut result := #[]
  for before in [:27] do
    for after in [:27] do
      let mut rises := #[]
      let mut legal := true
      let mut offset := 0
      for scale in #[9,3,1] do
        let a := (before / scale) % 3
        let b := (after / scale) % 3
        if a+1 < b || b+1 < a then legal := false
        for k in [:4] do
          if !poles[a]![k]! && poles[b]![k]! then
            rises := rises.push (offset+k)
        offset := offset + 4
      result := result.push (if legal then some rises else none)
  return result

structure Peaks where
  total : Nat
  single : Nat
  devices : Array Nat
  deriving Inhabited

/-- Advance one command at a time. Remove the expired turn-ons before adding
    new ones. Update all twelve peaks only on complete length-2000 windows. -/
def measure (s : Array UInt8) : IO Peaks := do
  unless s.size == horizon do throw (IO.userError "Incomplete sequence")
  let mut count := Array.replicate 12 0
  let mut peaks := Array.replicate 12 0
  let mut events := Array.mkEmpty horizon
  let mut prev := latch
  let mut M := 0
  let mut n := 0
  for k in [:horizon] do
    let a := s[k]!.toNat
    unless a < 27 do throw (IO.userError s!"Illegal pole code at command {k}")
    let some rise := moves[27*prev+a]! |
      throw (IO.userError s!"Two-level jump at command {k} from {prev} to {a}")
    prev := a
    if k ≥ window then
      for i in events[k-window]! do
        let c := count[i]!
        if c == 0 then throw (IO.userError "Negative event counter")
        count := count.set! i (c-1)
    events := events.push rise
    for i in rise do
      let c := count[i]!
      count := count.set! i (c+1)
    if k+1 ≥ window then
      let mut total := 0
      for i in [:12] do
        let c := count[i]!
        total := total + c
        if c > peaks[i]! then peaks := peaks.set! i c
      M := max total M
      n := n + 1
  unless n == 2001 do throw (IO.userError "Window count mismatch")
  return ⟨M, peaks.foldl max 0, peaks⟩

def run (folder : System.FilePath) : IO Unit := do
  let t ← IO.monoMsNow
  let low ← loadStage folder 7 11630 600
  let high ← loadStage folder 13 365 low.parent.size
  let nom ← loadStage folder 10 773 high.parent.size
  let mut memo : Std.HashMap (Array UInt8) Peaks := {}
  let mut hist := Array.replicate (window+1) 0
  let mut good : List (Array UInt8 × Array UInt8 × Array UInt8) := []
  let mut byHigh := 0
  for i in [:nom.parent.size] do
    let j := nom.parent[i]!
    let k := high.parent[j]!
    let a := low.trace k
    let b := high.trace j
    let c := nom.trace i
    let mut p := #[]
    for s in #[a,b,c] do
      let stats ← match memo.get? s with
        | none => measure s
        | some r => pure r
      if !memo.contains s then memo := memo.insert s stats
      unless stats.total ≤ 1777 do throw (IO.userError s!"Total budget violation at row {i}")
      p := p.push stats
    let cap := p.foldl (fun m r => max m r.single) 0
    hist := hist.modify cap (·+1)
    if p[1]!.single > 148 then byHigh := byHigh + 1
    if cap ≤ 149 then
      IO.println s!"terminal={i} parents=[{k},{j}] totals={p.map Peaks.total} peaks={p.map Peaks.single}"
      good := (a,b,c) :: good
  let mut entries := #[]
  for h in [:hist.size] do
    if hist[h]! ≠ 0 then entries := entries.push (h,hist[h]!)
  IO.println s!"histogram (device peak, terminal count) {entries}"
  IO.println s!"unique command strings={memo.size}, high-inductance exclusions={byHigh}"
  let nLow := (good.map Prod.fst).eraseDups.length
  let nHigh := (good.map (fun g => g.2.1)).eraseDups.length
  let nNom := (good.map (fun g => g.2.2)).eraseDups.length
  let nPairs := (good.map Prod.snd).eraseDups.length
  IO.println s!"survivors: distinct low={nLow}, high={nHigh}, nominal={nNom}, high/nominal pairs={nPairs}"
  unless entries == #[(147,2),(148,4),(150,12),(151,178),(152,394),(153,129),
                       (154,31),(155,21),(156,2)] do
    throw (IO.userError "Unexpected peak histogram")
  unless byHigh == 767 && memo.size == 566 && good.length == 6 && nLow == 1 && nPairs == 6 do
    throw (IO.userError "Unexpected survivor counts")
  IO.println s!"PASS 773 histories x 3 cases x 2001 windows x 12 gates, {(← IO.monoMsNow)-t} ms"

end Npc.Replay

def main (args : List String) : IO Unit := do
  if let [dir] := args then return ← Npc.Replay.run dir
  unless args.isEmpty do throw (IO.userError "Usage: lean --run scripts/Replay.lean [data-directory]")
  let cwd ← IO.currentDir
  for dir in [cwd / "data" / "direct", cwd / "work" / "LeanPaper2" / "data" / "direct",
              cwd / ".." / "p2review42" / "portable" / "direct",
              cwd / "work" / "p2review42" / "portable" / "direct"] do
    if ← (dir / "near10.map").pathExists then
      IO.println s!"Reading raw input from {dir}"
      return ← Npc.Replay.run dir
  throw (IO.userError "Cannot locate data/direct. Supply a path explicitly.")
