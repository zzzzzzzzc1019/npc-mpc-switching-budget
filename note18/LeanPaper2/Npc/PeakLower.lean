import Npc.Window
import Npc.Points

/- Reproducible from scripts/export_peak.py. Only lower bounds are claimed.
   A witness specifies one gate, one start and distinct rising-edge times. -/
namespace Npc.PeakLower
open Npc.Data Npc.Window
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

theorem overflowAt {w h : Nat} {b : Burst}
    (valid : b.g < 12 ∧ b.first ≤ 2000 ∧ b.ticks.length = h + 1)
    (sorted : ordered b.first (b.first + 2000) b.ticks = true)
    (events : b.ticks.all (hit w b.g) = true) : ¬ EachLimit w h := by
  intro limit
  have c := limit b.g valid.1 b.first valid.2.1
  have enough := many sorted events
  rw [valid.2.2] at enough
  omega

def witness1 : Burst := ⟨6, 891, [
  895, 902, 905, 911, 918, 924, 931, 933, 939, 947, 949, 960, 967, 970, 976, 987, 1000, 1007,
  1018, 1026, 1035, 1045, 1052, 1061, 1069, 1077, 1080, 1086, 1095, 1102, 1110, 1118, 1126, 1130, 1139, 1146,
  1155, 1178, 2162, 2201, 2208, 2217, 2224, 2231, 2238, 2246, 2252, 2260, 2263, 2270, 2278, 2283, 2290, 2296,
  2302, 2306, 2311, 2322, 2330, 2339, 2346, 2354, 2363, 2376, 2381, 2388, 2395, 2403, 2410, 2416, 2422, 2424,
  2430, 2437, 2439, 2446, 2454, 2460, 2463, 2469, 2476, 2479, 2490, 2493, 2497, 2500, 2507, 2511, 2519, 2525,
  2530, 2537, 2544, 2551, 2560, 2567, 2577, 2582, 2590, 2595, 2603, 2609, 2617, 2625, 2634, 2638, 2645, 2647,
  2654, 2661, 2664, 2666, 2673, 2680, 2682, 2684, 2692, 2699, 2701, 2709, 2711, 2719, 2722, 2731, 2740, 2743,
  2751, 2760, 2765, 2773, 2778, 2784, 2791, 2798, 2807, 2811, 2823, 2832, 2839, 2850, 2855, 2858, 2862, 2867,
  2874, 2885, 2887, 2890]⟩
theorem peak1 : ¬ EachLimit word1 147 := by
  apply overflowAt (b := witness1) <;> decide +kernel

def witness5 : Burst := ⟨10, 1131, [
  1132, 1135, 1142, 1148, 1150, 1159, 1162, 1166, 1169, 1174, 1181, 1186, 1192, 1197, 1204, 1211, 1218, 1225,
  1235, 1242, 1249, 1255, 1261, 1266, 1274, 1278, 1286, 1290, 1296, 1301, 1310, 1318, 1321, 1328, 1331, 1333,
  1340, 1347, 1349, 1355, 1357, 1363, 1365, 1372, 1379, 1386, 1389, 1395, 1404, 1412, 1418, 1424, 1432, 1440,
  1447, 1453, 1460, 1467, 1474, 1483, 1490, 1499, 1504, 1511, 1515, 1520, 1525, 1529, 1532, 1539, 1545, 1548,
  1554, 1561, 1568, 1575, 1581, 1587, 1594, 1600, 1612, 1614, 1620, 1630, 1636, 1645, 1656, 1666, 1680, 1687,
  1694, 1705, 1712, 1719, 1726, 1735, 1746, 1755, 1762, 1768, 1777, 1785, 1791, 1797, 1804, 1810, 1821, 1830,
  1837, 1859, 2846, 2871, 2878, 2883, 2894, 2900, 2909, 2916, 2923, 2931, 2938, 2943, 2946, 2955, 2959, 2966,
  2975, 2986, 2995, 3000, 3007, 3018, 3026, 3036, 3046, 3053, 3062, 3070, 3081, 3087, 3089, 3097, 3103, 3105,
  3112, 3114, 3121, 3130]⟩
theorem peak5 : ¬ EachLimit word5 147 := by
  apply overflowAt (b := witness5) <;> decide +kernel

def witness6 : Burst := ⟨8, 0, [
  845, 870, 876, 882, 890, 898, 907, 913, 921, 926, 935, 941, 944, 951, 956, 962, 971, 979,
  990, 996, 1003, 1010, 1021, 1029, 1039, 1048, 1055, 1064, 1072, 1083, 1088, 1090, 1098, 1104, 1106, 1113,
  1115, 1123, 1133, 1136, 1143, 1149, 1151, 1160, 1163, 1167, 1170, 1175, 1182, 1188, 1193, 1198, 1205, 1213,
  1220, 1228, 1237, 1244, 1251, 1257, 1262, 1268, 1276, 1280, 1288, 1292, 1299, 1302, 1312, 1320, 1323, 1330,
  1332, 1335, 1342, 1348, 1350, 1356, 1359, 1364, 1367, 1374, 1381, 1388, 1390, 1397, 1406, 1414, 1420, 1426,
  1434, 1442, 1449, 1455, 1461, 1469, 1476, 1485, 1492, 1500, 1506, 1512, 1516, 1521, 1526, 1530, 1533, 1540,
  1546, 1549, 1555, 1562, 1569, 1576, 1582, 1588, 1595, 1602, 1613, 1615, 1621, 1632, 1638, 1647, 1659, 1669,
  1682, 1690, 1697, 1708, 1715, 1723, 1730, 1741, 1751, 1759, 1765, 1774, 1783, 1789, 1795, 1802, 1809, 1820,
  1829, 1836, 1858]⟩
theorem peak6 : ¬ EachLimit word6 146 := by
  apply overflowAt (b := witness6) <;> decide +kernel

theorem from_high : ∀ p ∈ points, ∀ h, EachLimit p.word.high h → p.dev ≤ h := by
  intro p hp h ok
  simp only [points, List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with rfl|rfl|rfl|rfl|rfl|rfl
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak1 (weaken ok (by omega))
  · change 148 ≤ h
    exact Nat.le_of_not_gt fun lt => peak5 (weaken ok (by omega))
  · change 147 ≤ h
    exact Nat.le_of_not_gt fun lt => peak6 (weaken ok (by omega))
  · change 147 ≤ h
    exact Nat.le_of_not_gt fun lt => peak6 (weaken ok (by omega))

end Npc.PeakLower
