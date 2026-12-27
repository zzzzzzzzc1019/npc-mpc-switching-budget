"""Prove the connected components of *hard failure* that contain the seven
off-grid samples. Both sides are computed. No float is used for certification.
The output brackets are for physical inductance ratios on a 1e-18 lattice.
"""
import sys,csv,contextlib,io
from pathlib import Path
from endpoints import refine,GRID
from tube import forced,bracket,boundary,Q,F
from tables import root
from physical import trace
if not __debug__:raise RuntimeError('Assertions required')
probes=(7318,7424,7503,7538,12794,12851,12978)
digits=10**18
def case(e):
    _,k,fail,m,peak,*_=trace(F(9,10),e/100,7054,7800)
    assert fail in ('V','M','')
    c=(90,7054,e,7054,k,fail=='V')
    g,last,count,_=forced(*c,require_pass=not fail)
    a={u:t for *_,u,t,j in g if t>=0}
    assert last==k and set(a)==set(range(30,k+1))
    assert all(t<0 or a[u]==t for *_,u,t,j in g)
    if fail=='M':assert count>1777
    return c,g,a,fail

def bridge(g,p,q,active):
    # Starting at the rational point beyond the active root, verify the
    # new action string back to the root, except for the reversed guard.
    k,t,j=active
    assert q[k]==j and all(q[u]==p[u] for u in range(30,k))
    skipped=0
    for lo,_,l,h,C,u,m,r in g:
        if (u,m,r)==(k,j,t):
            skipped+=1
        else:
            assert lo*Q*Q-max(abs(l),abs(h))*Q-C>0,(u,m,r)
    assert skipped==1

def outward(e0,side):
    e=F(e0)
    c,g,a,bad=case(e)
    assert bad
    for count in range(1,101):
        zi,_,zo,active=bracket(g,side)
        mark=boundary(g,side,zo)
        assert mark and mark[:3]==active and mark[1]>=0,(e0,count,side,zi,zo,active)
        with contextlib.redirect_stdout(io.StringIO()):
            lo,hi=refine(c,g,a,side)
        assert hi-lo==1 and hi*Q<=zo*GRID
        other=e/(1+side*F(hi,GRID))
        # |relative gain| at the root from this new centre is at most 1/Q.
        assert (hi-lo)*Q<GRID+side*hi
        z=case(other)
        bridge(z[1],a,z[2],active)
        print('edge',e0,side,count,*mark,bad,'to',z[-1] or 'pass',flush=True)
        if not z[-1]:
            x=e/(1+side*F(lo,GRID))
            left,right=sorted((x/10000,other/10000))
            L=(left*digits)//1
            R=-((-right*digits)//1)
            assert R-L==1
            return (L,R,mark[3],count,*active)
        e=other
        c,g,a,bad=z
    raise RuntimeError("Continuation limit")
def verify(records):
    assert [z[0] for z in records]==list(probes)
    lower=0;prev=F(7,10)
    for z in records:
        key,L,U,_,_,_,_,_,R,T,*_=z
        assert prev<F(L,digits)<F(U,digits)<F(key,10000)<F(R,digits)<F(T,digits)<F(13,10)
        assert L//(digits//1000)==T//(digits//1000)
        lower+=R-U
        prev=F(T,digits)
    print('union length at least',lower,'units of 1e-18')
    for h in (10**15,5*10**14):
        spans=sorted((z[2]%h,z[8]%h) for z in records)
        end=length=0
        for l,r in spans:
            assert 0<l<r<h and r-l<=lower<h
            length+=max(0,r-max(l,end))
            end=max(r,end)
        print('phase lower bound',length,'/',h)
if __name__=='__main__':
    rows=[]
    for e in (map(int,sys.argv[1:]) if len(sys.argv)>1 else probes):
        row=(e,*outward(e,1),*outward(e,-1))
        rows.append(row)
        print('COMPONENT',*row,flush=True)
    if len(sys.argv)==1:
        verify(rows)
        f=root/'components.csv'
        if f.exists():
            with f.open() as src:
                assert list(csv.reader(src))[1:]==[list(map(str,row)) for row in rows]
