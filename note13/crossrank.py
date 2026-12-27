"""Optional slow check of all 12,002 winner/runner-up inputs by another interval kernel.
Examples: python -B crossrank.py (all) or python -B crossrank.py 0 6 (one residue).
This checks the two full upper envelopes, not the exclusions of the other designs.
"""
from tables import load,root,sys
from cross12 import repeat,F
import time
def run(residue=0,stride=1,stop=None):
    assert 0<=residue<stride
    pool={}
    for f in ('base.csv.gz','cert6001.csv.gz'):
        for row in load(root/f):
            n,l,e,h=row[:4]
            if n!=105:continue
            for q in (7423,7339):
                if l<=q<=h:
                    assert not row[5] and (e,q) not in pool
                    pool[e,q]=row
    assert len(pool)==12002
    seen=0;start=time.monotonic()
    for i,(e,q) in enumerate(sorted(pool)):
        if i%stride!=residue:continue
        row=pool[e,q]
        result=repeat(105,q,F(e,100))
        assert result[0]!='unknown',(e,q,result)
        m,peak,lo,hi=result
        assert m==row[6]<=1777 and peak<8 and (lo,hi)==row[8:],(e,q,result,row)
        assert abs(peak-row[7]/1e9)<1.0001e-9
        seen+=1
        if seen%200==0 or stop is not None:print('verified',seen,e,q,round(time.monotonic()-start,2),flush=True)
        if stop and seen==stop:return
    assert seen==len(range(residue,len(pool),stride))
    print('PASS',residue,stride,seen)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
