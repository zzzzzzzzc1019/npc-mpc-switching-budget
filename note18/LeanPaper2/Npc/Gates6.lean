import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g6_0 : passesGate word6 147 0 = true := by decide +kernel
theorem g6_1 : passesGate word6 147 1 = true := by decide +kernel
theorem g6_2 : passesGate word6 147 2 = true := by decide +kernel
theorem g6_3 : passesGate word6 147 3 = true := by decide +kernel
theorem g6_4 : passesGate word6 147 4 = true := by decide +kernel
theorem g6_5 : passesGate word6 147 5 = true := by decide +kernel
theorem g6_6 : passesGate word6 147 6 = true := by decide +kernel
theorem g6_7 : passesGate word6 147 7 = true := by decide +kernel
theorem g6_8 : passesGate word6 147 8 = true := by decide +kernel
theorem g6_9 : passesGate word6 147 9 = true := by decide +kernel
theorem g6_10 : passesGate word6 147 10 = true := by decide +kernel
theorem g6_11 : passesGate word6 147 11 = true := by decide +kernel
theorem ok6 : EachLimit word6 147 := from12 g6_0 g6_1 g6_2 g6_3 g6_4 g6_5 g6_6 g6_7 g6_8 g6_9 g6_10 g6_11
end Npc.Gates
