import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g0_0 : passesGate word0 140 0 = true := by decide +kernel
theorem g0_1 : passesGate word0 140 1 = true := by decide +kernel
theorem g0_2 : passesGate word0 140 2 = true := by decide +kernel
theorem g0_3 : passesGate word0 140 3 = true := by decide +kernel
theorem g0_4 : passesGate word0 140 4 = true := by decide +kernel
theorem g0_5 : passesGate word0 140 5 = true := by decide +kernel
theorem g0_6 : passesGate word0 140 6 = true := by decide +kernel
theorem g0_7 : passesGate word0 140 7 = true := by decide +kernel
theorem g0_8 : passesGate word0 140 8 = true := by decide +kernel
theorem g0_9 : passesGate word0 140 9 = true := by decide +kernel
theorem g0_10 : passesGate word0 140 10 = true := by decide +kernel
theorem g0_11 : passesGate word0 140 11 = true := by decide +kernel
theorem ok0 : EachLimit word0 140 := from12 g0_0 g0_1 g0_2 g0_3 g0_4 g0_5 g0_6 g0_7 g0_8 g0_9 g0_10 g0_11
end Npc.Gates
