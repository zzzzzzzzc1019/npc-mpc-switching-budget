import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g1_0 : passesGate word1 148 0 = true := by decide +kernel
theorem g1_1 : passesGate word1 148 1 = true := by decide +kernel
theorem g1_2 : passesGate word1 148 2 = true := by decide +kernel
theorem g1_3 : passesGate word1 148 3 = true := by decide +kernel
theorem g1_4 : passesGate word1 148 4 = true := by decide +kernel
theorem g1_5 : passesGate word1 148 5 = true := by decide +kernel
theorem g1_6 : passesGate word1 148 6 = true := by decide +kernel
theorem g1_7 : passesGate word1 148 7 = true := by decide +kernel
theorem g1_8 : passesGate word1 148 8 = true := by decide +kernel
theorem g1_9 : passesGate word1 148 9 = true := by decide +kernel
theorem g1_10 : passesGate word1 148 10 = true := by decide +kernel
theorem g1_11 : passesGate word1 148 11 = true := by decide +kernel
theorem ok1 : EachLimit word1 148 := from12 g1_0 g1_1 g1_2 g1_3 g1_4 g1_5 g1_6 g1_7 g1_8 g1_9 g1_10 g1_11
end Npc.Gates
