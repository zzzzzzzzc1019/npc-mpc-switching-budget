import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Test the R2 local criterion on adjacent horizons. Run with assertions enabled."""
from transition import *

from survey import layers
from npc2_certify import proof

def count(w):
    return sum(map(int,w))

def audit(box):
    pairs=scores3(box)
    lo=min(v[0] for v,_ in pairs)-1
    hi=max(v[1] for v,_ in pairs)+1
    assert 0<lo<hi<X
    assert all(pairs[0][1][0]>p[1][1] for p in pairs[1:])
    output=[]
    for n,row in enumerate(tree(box,48),1):
        if n<20: continue
        b=1777*n//2000
        if n<=46:
            margin0=[]; margin1=[]
            for x,y,w,p in row:
                ok=count(w)<=b
                if x<=lo: assert not ok,(box,n,'low')
                if y>=hi: assert ok,(box,n,'high')
                if x<=hi and y>=lo:
                    assert p[:21] in [q[:n] for q in paths],(box,n,'prefix')
                    assert ok==(p[16]==10),(box,n,'flip')
                    (margin1 if ok else margin0).append(abs(b-count(w)))
            assert margin0 and margin1
            output.append((*box,n,b,len(row),lo,hi,min(margin0),min(margin1)))
        else:
            assert runs((w for x,y,w,p in row),b)==1,(box,n,'run')
            end=[count(w) for x,y,w,p in row if y==X]
            assert end and max(end)<=b
            assert all(count(w)>b for x,y,w,p in row if x<=hi)
            output.append((*box,n,b,len(row),lo,hi,'',''))
    return output

if __name__=='__main__':
    assert __debug__
    cuts=[F(124494+j,100000) for j in range(30)]
    assert cuts[0]<F('1.244958316233962')<F('1.245213273768680')<cuts[-1]
    data=[row for box in pairwise(cuts) for row in audit(box)]
    assert len(data)==29*29
    with Path(__file__).with_name('continuation.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow('ell_lo ell_hi N B rows lo hi fail_excess_min pass_slack_min'.split())
        out.writerows(data)
    print('boxes',len(cuts)-1,'x 29 horizons',len(data),'prefix criterion 20-46; one run 47-48',flush=True)
    e=F('1.245')
    for n,row in enumerate(layers(e,49),1):
        if n<20: continue
        b=1777*n//2000
        assert all(i<j for _,_,_,_,i,j in row)
        c=runs((w for w,*_ in row),b)
        assert c==(1 if n in (47,48) else 2)
        if n>=45:
            vals=[]
            for x in ('.00061800','.00061820','.00061842','.00061850'):
                v=proof(F(x),[(e,e)]*n,F(1,10**9))
                assert v
                vals.append(sum(v[1]))
            print(n,b,c,vals,flush=True)
