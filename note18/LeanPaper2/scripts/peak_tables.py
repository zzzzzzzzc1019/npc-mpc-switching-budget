"""Emit proof goals only. Every flag is evaluated by Lean's kernel."""
from pathlib import Path
dst=Path(__file__).resolve().parents[1]/'Npc'
for i,h in enumerate([140,148,142,142,142,148,147]):
    s = """import Npc.Peak
import Npc.Points
namespace Npc.Gates
open Npc.Peak Npc.Window Npc.Data
set_option maxRecDepth 16384
set_option maxHeartbeats 8000000
"""
    for g in range(12):
        s+=f'theorem g{i}_{g} : passesGate word{i} {h} {g} = true := by decide +kernel\n'
    s+=f'theorem ok{i} : EachLimit word{i} {h} := from12 '+' '.join(f'g{i}_{g}' for g in range(12))+'\n'
    s+='end Npc.Gates\n'
    (dst/f'Gates{i}.lean').write_text(s,encoding='utf8')
