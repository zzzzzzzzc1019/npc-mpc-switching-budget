import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g4_0 : passesGate word4 142 0 = true := by decide +kernel
theorem g4_1 : passesGate word4 142 1 = true := by decide +kernel
theorem g4_2 : passesGate word4 142 2 = true := by decide +kernel
theorem g4_3 : passesGate word4 142 3 = true := by decide +kernel
theorem g4_4 : passesGate word4 142 4 = true := by decide +kernel
theorem g4_5 : passesGate word4 142 5 = true := by decide +kernel
theorem g4_6 : passesGate word4 142 6 = true := by decide +kernel
theorem g4_7 : passesGate word4 142 7 = true := by decide +kernel
theorem g4_8 : passesGate word4 142 8 = true := by decide +kernel
theorem g4_9 : passesGate word4 142 9 = true := by decide +kernel
theorem g4_10 : passesGate word4 142 10 = true := by decide +kernel
theorem g4_11 : passesGate word4 142 11 = true := by decide +kernel
theorem ok4 : EachLimit word4 142 := from12 g4_0 g4_1 g4_2 g4_3 g4_4 g4_5 g4_6 g4_7 g4_8 g4_9 g4_10 g4_11
end Npc.Gates
