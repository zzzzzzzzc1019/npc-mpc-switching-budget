"""Verify Note 11, frozen records. Python >=3.10, no third party packages."""
import csv
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from collections import Counter
from bisect import bisect_left,insort
if not __debug__:raise RuntimeError('assertions required')
ROOT=Path(__file__).resolve().parent
N=2000
B=1777
D=10**18
STATES=list(product((-1,0,1),repeat=3))

def windows(ms):
    z=sum(ms[:N])
    out=[z]
    for a,b in zip(ms,ms[N:]):
        z+=b-a
        out.append(z)
    return out

def peak(ms):return max(windows(ms))

def rank(gs):
    # Direct rolling order statistic. Duplicates are retained.
    pool=sorted(x for row in gs[:N] for x in row)
    h=3*N-B-1
    cut=pool[h]
    for old,new in zip(gs,gs[N:]):
        for x,y in zip(old,new):
            assert pool.pop(bisect_left(pool,x))==x
            insort(pool,y)
        cut=max(cut,pool[h])
    return cut

def cuts(f):
    # For the stored lower endpoints F_m in units 10^-18.
    # Differences err by at most one unit, slopes introduce at most a factor six.
    return tuple(min(max((f[a]-f[b])*(6//(b-a))
                         for b in range(r+1,4)) for a in range(r+1)) for r in range(3))

def audit(n,rows,scale=10**6):
    v,w=[(4,5000),(8,6000),(15,8000)][n-1]
    step=D//scale
    assert step*scale==D and w*scale%10**6==0
    src=w*scale//10**6
    gr=[];ids=[];ms=[];cost=[]
    assert len(rows)==2*N
    for k,(label,j,s,t,*r) in enumerate(rows):
        assert n==label and j==k and (k==0 or s==rows[k-1][3])
        u=r[::2];f=r[1::2]
        for m,a in enumerate(u):
            assert 0<=a<=26
            delta=[abs(x-y) for x,y in zip(STATES[s],STATES[a])]
            assert max(delta)<=1 and sum(delta)==m
        base=[6*b+m*src*step for m,b in enumerate(f)]
        m=u.index(t)
        assert all(base[m]+6<base[a] for a in range(4) if a!=m)
        ms.append(m);ids.append(u);cost.append(f)
        gr.append(cuts(f))
    z=rank(gr)
    lo=z-6;hi=z+6
    assert lo>0
    left=[];right=[];tie=[];active=[]
    for k,(u,f) in enumerate(zip(ids,cost)):
        bound=min(6*(x+1)+m*hi for m,x in enumerate(f))
        poss=sorted((u[m],m) for m,x in enumerate(f) if 6*x+m*lo<=bound)
        if len(poss)>1:active.append((k,poss))
        left.append(max(m for a,m in poss))
        right.append(min(m for a,m in poss))
        tie.append(poss[0][1])
    assert len(active)==1 and len(active[0][1])==2
    assert peak(left)>B and peak(right)<=B and peak(tie)>B
    # Grid cuts with all boundary uncertainties checked.
    C=[]
    for triple in gr:
        a=tuple(max(0,(x-6+step-1)//step) for x in triple)
        b=tuple(max(0,(x+6)//step+1) for x in triple)
        assert a==b and a[0]>=a[1]>=a[2]
        C.append(a)
    def response(q):return [sum(x>q for x in tr) for tr in C]
    assert response(src)==ms
    L=max(tr[m] for tr,m in zip(C,ms) if m<3)
    R=min(tr[m-1]-1 for tr,m in zip(C,ms) if m>0)
    q=rank(C)
    assert 0<L<=src<=R and q<=L
    assert peak(response(q-1))>B>=peak(response(q))
    assert response(L)==response(R)==ms
    assert response(L-1)!=ms and response(R+1)!=ms
    new=response(q);before=response(L-1)
    changes=[j for j,(a,b) in enumerate(zip(ms,new)) if a!=b]
    m0=peak(ms);m1=peak(before)
    # Verify slack formula across *every* possible integer budget.
    assert m1-m0==max(g-(m0-u) for g,u in zip(windows([x-y for x,y in zip(before,ms)]),windows(ms)))
    assert (q==L)==(m0<=B<m1)
    print(f'W{n} scale={scale} threshold={(z/D):.16g} +/-6e-18',active,
          'peaks',peak(left),peak(tie),peak(right),
          'M',m0,'cell',L,R,'before',m1,'#new',m1-m0,'q',q,'grid prev/at',peak(response(q-1)),peak(new),
          'changes',len(changes),'first',changes[:4],'total',sum(new))
    return (q,L,R,changes[0] if changes else -1,m0,m1)
def run():
    with (ROOT/'frozen.csv').open() as fh:
        rd=csv.reader(fh);next(rd)
        data=[list(map(int,r)) for r in rd]
    assert len(data)==12000
    for scale in (10**5,10**6,10**9):
        for n in (1,2,3):audit(n,data[(n-1)*4000:n*4000],scale)
if __name__=='__main__':run()
