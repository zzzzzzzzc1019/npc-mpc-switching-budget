import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Deterministic first-window inner bounds. Run python -B pathbox.py. No control I/O."""
from pathlib import Path
from fractions import Fraction as Q
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import csv,sys
here=Path(__file__).resolve().parent

import npc2_certify as a
a.signal=lru_cache(None)(a.signal)
a.span=lru_cache(None)(a.span)
S=10000*a.H
x0=30*a.H
def score(i,d,k,s):
    i1,d1=a.stepI(i,d,k,s,a.one)
    r=a.signal(k+2)
    for m,t in a.adj[s]:
        i2,d2=a.stepI(i1,d1,k+1,t,a.one)
        I=a.total(a.sq(a.sub(u,v)) for u,v in zip(i2,r))
        D=a.sq(d2)
        if I[0]>225*a.H or D[0]>64*a.H:continue
        ok=I[1]<=225*a.H and D[1]<=64*a.H
        l,h=a.add(I,a.mul(D,3))
        yield m,t,l,h,ok
def get(box):
    i,d,s=a.signal(0),(0,0),13
    L,U,kl,ku=0,417*a.H,-1,-1
    M=0;gap=S
    for k in range(2000):
        pool=list(score(i,d,k,s))
        sure=[p for p in pool if p[4]]
        if not sure:return k
        low=min(p[2] for p in pool)
        high=min(p[3] for p in sure)
        can=[p for p in sure if p[3]<=low+x0]
        if not can:return k
        m,t,_,v,_=min(can,key=lambda p:(p[0],p[3],p[1]))
        if v-low>L:L,kl=v-low,k
        for n,u,b,_,_ in pool:
            if n<m and b-high<U:U,ku=b-high,k
            if n==m and u!=t:gap=min(gap,b-v)
        if gap<=0 or U<=x0:return k
        i,d=a.stepI(i,d,k,s,box)
        s=t
        M+=m
    assert M<=1777 and L<=x0<U
    return M,M-m,L,U,gap,kl,ku
def job(j):
    c=Q(j,100)
    failed=[]
    for p in [7,8,9,10,11]:
        rad=Q(1,10**p)
        box=max(Q('.7'),c-rad),min(Q('1.3'),c+rad)
        w=get(box)
        if isinstance(w,int):
            failed.append(w); continue
        return j,*box,p,*w,','.join(map(str,failed))
    raise AssertionError(j)
if __name__=='__main__':
    assert __debug__
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(job,range(70,131)))
    with (here/'pathbox.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow('j lo hi p M Q L U gap kl ku failed_steps'.split());wr.writerows(rows)
    print('M',min(r[4] for r in rows),max(r[4] for r in rows))
    print('p histogram',{p:sum(r[3]==p for r in rows) for p in range(7,12)})
    print('domain fraction',float(sum(r[2]-r[1] for r in rows)/Q('.6')))
    print('tightest lower, upper, same cost gap')
    for i in [6,7,8]:
        r=(max if i==6 else min)(rows,key=lambda r:r[i])
        print(r[0],r[i],r[i]/S)
    print('nominal',rows[30])
