import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g5_0 : passesGate word5 148 0 = true := by decide +kernel
theorem g5_1 : passesGate word5 148 1 = true := by decide +kernel
theorem g5_2 : passesGate word5 148 2 = true := by decide +kernel
theorem g5_3 : passesGate word5 148 3 = true := by decide +kernel
theorem g5_4 : passesGate word5 148 4 = true := by decide +kernel
theorem g5_5 : passesGate word5 148 5 = true := by decide +kernel
theorem g5_6 : passesGate word5 148 6 = true := by decide +kernel
theorem g5_7 : passesGate word5 148 7 = true := by decide +kernel
theorem g5_8 : passesGate word5 148 8 = true := by decide +kernel
theorem g5_9 : passesGate word5 148 9 = true := by decide +kernel
theorem g5_10 : passesGate word5 148 10 = true := by decide +kernel
theorem g5_11 : passesGate word5 148 11 = true := by decide +kernel
theorem ok5 : EachLimit word5 148 := from12 g5_0 g5_1 g5_2 g5_3 g5_4 g5_5 g5_6 g5_7 g5_8 g5_9 g5_10 g5_11
end Npc.Gates
