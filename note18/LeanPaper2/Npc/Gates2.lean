import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
theorem g2_0 : passesGate word2 142 0 = true := by decide +kernel
theorem g2_1 : passesGate word2 142 1 = true := by decide +kernel
theorem g2_2 : passesGate word2 142 2 = true := by decide +kernel
theorem g2_3 : passesGate word2 142 3 = true := by decide +kernel
theorem g2_4 : passesGate word2 142 4 = true := by decide +kernel
theorem g2_5 : passesGate word2 142 5 = true := by decide +kernel
theorem g2_6 : passesGate word2 142 6 = true := by decide +kernel
theorem g2_7 : passesGate word2 142 7 = true := by decide +kernel
theorem g2_8 : passesGate word2 142 8 = true := by decide +kernel
theorem g2_9 : passesGate word2 142 9 = true := by decide +kernel
theorem g2_10 : passesGate word2 142 10 = true := by decide +kernel
theorem g2_11 : passesGate word2 142 11 = true := by decide +kernel
theorem ok2 : EachLimit word2 142 := from12 g2_0 g2_1 g2_2 g2_3 g2_4 g2_5 g2_6 g2_7 g2_8 g2_9 g2_10 g2_11
end Npc.Gates
