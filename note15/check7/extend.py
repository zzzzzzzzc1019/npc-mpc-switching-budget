"""Inner intervals of q forced to fail at specified fixed inductance ratios."""
from fractions import Fraction as F
from pathlib import Path
import sys,csv
if not __debug__:raise RuntimeError('turn on assertions')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'confirm'))
import dualcheck as d
T=10**12
fields='e7 seed_q10 lo12 hi12 first_k last_k M'.split()
def witness(e7,code):
    assert 7000000<=e7<=13000000
    w=d.center(1063000,F(code,10))
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for m in d.snap['on']:total.append(total[-1]+m)
    lo,hi=0,30000*T
    for k,(e,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,g,r)
        a,m,_,I,_,Z=d.select(row,w)
        for j,n,L,_,z,_ in row:
            if a==j:continue
            b=1000*(L-I)+1063*(z-Z)
            c=1000*(n-m)
            assert 10*b+code*c>0
            if c>0:lo=max(lo,(-b*T)//c+1)
            if c<0:hi=min(hi,(b*T-1)//(-c))
        total.append(total[-1]+m//d.SS)
        if k>=1999 and total[-1]-total[k-1999]>1777:
            assert lo<=code*(T//10)<=hi
            return (e7,code,lo,hi,k-1999,k,total[-1]-total[k-1999])
        x,h=d.step(x,h,s,e,F(e7,1000));s=a
    raise AssertionError((e7,code))
def chain(rows):
    with (base.parent/'repairproof'/'intervals.csv').open() as f:
        start=F(list(csv.DictReader(f))[-1]['q_hi'])*T
    assert start.denominator==1
    cur=int(start)
    ans=[]
    while True:
        ok=[t for t in rows if t[2]<=cur<t[3]]
        if not ok:return cur,ans
        t=max(ok,key=lambda z:z[3])
        ans.append(t);cur=t[3]
def validate():
    with (base/'extension.csv').open() as f:
        rows=[tuple(map(int,z)) for z in list(csv.reader(f))[1:]]
    for t in rows:assert t==witness(*t[:2])
    end,active=chain(rows)
    assert rows==active and end>=7415*T
    print('Contiguous exclusion through q*10^12',end,'prefixes',len(active))
if __name__=='__main__':validate()
