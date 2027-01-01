"""Recompute the finite integer minima underlying the lower bounds.
Without flags, check six free lattice minima and the nominal short blocks.
--all includes the 51 priced dynamic programs. --trial checks two priced cases.
"""
from blocks import run, fast, tri
from pathlib import Path
import csv, sys

if not __debug__: raise RuntimeError('Enable assertions')
src = Path(__file__).with_name('phases.csv')
rows = list(csv.DictReader(src.open()))
assert [int(r['start_t']) for r in rows] == list(range(50))
assert all((r['L_1e4'],r['h'],r['price_1e6'],r['capped'])==('7500','50','80000','0') for r in rows)
assert min(int(r['Q_1e12']) for r in rows) == 394118622114486
for L, target in [(7000,(173296274669360,233163544663514,242860729690862)),
                  (7500,(173303779112528,233156970904806,242926168072230))]:
    for h, expected in zip((5,25,50),target):
        z=fast(h,L)
        assert min(z)==expected
        for t in (0,h-1,int(z.argmin())):
            assert z[t]==2*sum(tri(i,h,L) for i in range(t,1000+t,h))
assert [2*sum(tri(t,h,10000) for t in range(161,1161,h)) for h in (5,25)] == [173352493901086,235182267753000]
print("Free lattice minima and nominal short blocks verified.")
if '--all' in sys.argv or '--trial' in sys.argv:
    for r in rows:
        j=int(r['start_t'])
        if '--all' in sys.argv or j==36:
            assert run(7500,50,80000,phase=j)==int(r['Q_1e12'])
    assert run(10000,50,80000,phase=11)==395782693005122
    print('Priced checks completed for requested phases.')
