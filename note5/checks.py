import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Deterministic finite checks for the R2 screen. Keep assertions enabled."""
from transition import *

import npc4_physics as old
from npc2_certify import proof
from collections import defaultdict
from math import comb

def fibres(w,points,xcut,ecut,allowed):
    scale=10000*old.H
    def visit(box,test,kind,depth=0):
        rows=[(old.signal(0),(0,0),13,0,417*old.H,())]
        for k,d in enumerate(w):
            nxt=[]
            for i,delta,s,l,r,p in rows:
                y,z=old.stepI(i,delta,k,s,box)
                for m,t,x,v in old.children(i,delta,s,k,l,r):
                    if m==int(d):
                        nxt.append((y,z,t,x,v,p+(t,)))
            rows=nxt
        if test(rows):
            return 1
        assert depth<16,(kind,box)
        a,b=box
        mid=(a+b)/2
        return visit((a,mid),test,kind,depth+1)+visit((mid,b),test,kind,depth+1)
    for e,x in points:
        # New kernel direct checks over the whole tolerance witness strip.
        band=[int((F(x)+r*F('.00001'))*S) for r in (-1,1)]
        row=list(tree((F(e),)*2,len(w),*band))[-1]
        assert {word for _,_,word,_ in row}=={w}
        assert len({p for _,_,_,p in row})==1
    outer=(F('.7'),F('1.3'))
    x,y=(F(v)*scale for v in xcut)
    print('word',w,'old kernel boxes A, x, ell',
          visit(outer,lambda rs:all(r[5] in allowed for r in rs),'A'),
          visit(outer,lambda rs:all(r[4]<x or r[3]>y for r in rs),'x'),
          visit(tuple(map(F,ecut)),lambda rs:not rs,'ell'))

def schedules(n,B):
    safe=set()
    failed=0
    groups=[{},{}]
    def pad(p):
        return p+(p[-1] if p else 13,)*(n-len(p))
    def walk(p,s,c,reached):
        nonlocal failed
        if len(p)==n:
            safe.add(p)
            return
        for m,t in legal[s]:
            if c+m<=B:
                walk(p+(t,),t,c+m,p+(t,) if c<B==c+m else reached)
                continue
            failed+=1
            if c==B:
                assert reached is not None
                key=pad(reached)
                assert groups[1].setdefault(key,reached)==reached
            else:
                v=next(j for h,j in legal[s] if h==1)
                key=pad(p+(v,))
                assert groups[0].setdefault(key,p)==p
    walk((),13,0,() if B==0 else None)
    for g in groups:
        assert set(g)<=safe
    one=[comb(n,j)*2**((j+1)//2) for j in range(n+1)]
    val=sum(one[a]*one[b]*one[c] for a,b,c in product(range(n+1),repeat=3) if a+b+c<=B)
    assert len(safe)==val
    return failed,len(groups[0]),len(groups[1]),len(safe)

if __name__=='__main__':
    assert __debug__
    fibres('110000000000',[('1','.0136'),('.8','.0177')],('.015','.016'),('.85','.90'),{(14,)+(11,)*11})
    fibres('2000001111',[('1','.002'),('.7','.0035')],('.0032','.0033'),('.80','.85'),{(11,)*6+(14,13,10,11),(11,)*6+(14,11,10,1)})
    print('N B first-failure histories, groups below / at B, legal H')
    for n in range(1,6):
        for B in range(min(3*n,5)):
            print(n,B,*schedules(n,B))
    # Worst-path condition: at most one nonzero, Q on the first nonzero index.
    z=F(3,5)
    P=1+z+z*z+z**3
    for n in range(1,81):
        mass=1/P**n+sum((P-1)/P**j/P**(n-j) for j in range(1,n+1))
        assert mass==(1+n*(P-1))/P**n
        tail=1/P**n+sum((P-1)/P**j for j in range(1,n+1) if 2*(n-j)<=n)
        assert tail==P**(1-((n+1)//2))
    print('E9 tail checked for n=1..80 at z=3/5')
