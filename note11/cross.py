"""Recompute a range directly. Only the trial code and the proposed inverse
are read as inputs. Two neighbouring tests certify the frozen optimal code.
Examples: python -B cross.py 0.8 0 2000
"""
import orbit,csv,sys
from pathlib import Path
from fractions import Fraction as F
FILES={'0.4':'loop.csv','0.8':'loop08.csv','1.5':'loop15.csv'}
def rows(v):
    with (Path(__file__).parent/FILES[v]).open() as f:
        return list(csv.DictReader(f))
def check(row,q,v):
    assert int(row['q'])==q
    keys='M qnext freeze_prev freeze_at first_diff peak_lo_nV peak_hi_nV mse_lo_1e12 mse_hi_1e12'.split()
    data=tuple(int(row[j]) for j in keys)
    obs=orbit.evaluate(q,100000,F(v),proposal=data[1])
    assert obs==data,(v,q,obs,data)
if __name__=='__main__':
    v=sys.argv[1]
    a,b=map(int,sys.argv[2:4])
    rs=rows(v)
    for q in range(a,b+1):
        check(rs[q],q,v)
        if q%100==0:print(v,q,flush=True)
    print('PASS',v,a,b,flush=True)
