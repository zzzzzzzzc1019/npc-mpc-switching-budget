import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g3_0 : passesGate word3 142 0 = true := by decide +kernel
theorem g3_1 : passesGate word3 142 1 = true := by decide +kernel
theorem g3_2 : passesGate word3 142 2 = true := by decide +kernel
theorem g3_3 : passesGate word3 142 3 = true := by decide +kernel
theorem g3_4 : passesGate word3 142 4 = true := by decide +kernel
theorem g3_5 : passesGate word3 142 5 = true := by decide +kernel
theorem g3_6 : passesGate word3 142 6 = true := by decide +kernel
theorem g3_7 : passesGate word3 142 7 = true := by decide +kernel
theorem g3_8 : passesGate word3 142 8 = true := by decide +kernel
theorem g3_9 : passesGate word3 142 9 = true := by decide +kernel
theorem g3_10 : passesGate word3 142 10 = true := by decide +kernel
theorem g3_11 : passesGate word3 142 11 = true := by decide +kernel
theorem ok3 : EachLimit word3 142 := from12 g3_0 g3_1 g3_2 g3_3 g3_4 g3_5 g3_6 g3_7 g3_8 g3_9 g3_10 g3_11
end Npc.Gates
