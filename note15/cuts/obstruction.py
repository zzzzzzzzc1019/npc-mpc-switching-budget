"""Find a q-interval of common failure over a whole v-slab. Strict margins."""
from pathlib import Path
import sys,json
from fractions import Fraction as F
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'confirm'))
import dualcheck as d
if not __debug__: raise SystemExit('Use assertions.')
P=10**12
def bounds(e5,q=7392,vl=1049494,vh=1050396):
    assert 70000<=e5<=130000 and vl<=1050000<=vh
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for u in d.snap['on']:total.append(total[-1]+u)
    lo,hi=0,30000*P
    for k,(e,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,g,r)
        a,m,_,i,_,z=d.select(row,d.center(1050000,q))
        for j,n,I,_,Z,_ in row:
            if j==a:continue
            b=(I-i)*10**6+min((Z-z)*vl,(Z-z)*vh)
            c=(n-m)*10**6
            if c==0 and b<=0:return None
            if c>0:lo=max(lo,(-b*P)//c+1)
            if c<0:hi=min(hi,(b*P-1)//(-c))
            if hi<lo:return None
        total.append(total[-1]+m//d.SS)
        if k>=1999 and total[-1]-total[k-1999]>1777:
            return dict(e5=e5,q_seed=str(q),vl6=vl,vh6=vh,lo12=lo,hi12=hi,first=k-1999,last=k,M=total[-1]-total[k-1999])
        x,h=d.step(x,h,s,e,F(e5,10));s=a
    return None
if __name__=='__main__':
    b=bounds(129567)
    assert b==dict(e5=129567,q_seed='7392',vl6=1049494,vh6=1050396,
                   lo12=7386446087237938,hi12=7394523159606331,first=1870,last=3869,M=1778)
    assert b['lo12']<7392*P<7393*P<b['hi12']
    assert b['vl6']*10**10<10494948164649647<10503955039894821<b['vh6']*10**10
    print(json.dumps(b,indent=2))
