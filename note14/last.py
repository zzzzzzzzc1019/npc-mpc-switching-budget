"""One historical constraint becomes irreversible under bounded prices.
Six frozen rows of per-candidate bounds and the original gate count history.
"""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import csv,gzip
p=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError
A=list(product((-1,0,1),repeat=3))
def load():
    with gzip.open(p.parent/'note13'/'s23.csv.gz','rt') as f:
        old=[list(map(int,row)) for row in list(csv.reader(f))[1:]]
    assert len(old)==4000
    R={k:{} for k in range(2771,2777)}
    with (p/'last.csv').open() as f:
        for k,s,a,j,m,x,y,c in (map(int,l) for l in list(csv.reader(f))[1:]):
            assert s==old[k-1][1] and a==old[k][1] and j not in R[k]
            assert m==sum(abs(t-v) for t,v in zip(A[s],A[j]))
            R[k][j]=(m,x,y,c)
    for k,r in R.items():
        s=old[k-1][1]
        assert set(r)=={j for j,t in enumerate(A) if max(abs(x-y) for x,y in zip(t,A[s]))<=1}
    return old,R
u=10**12
def f(row,v,q=0):
    m,x,y,_=row
    return tuple(600*(x+e+v*(y+e))/u+m*q for e in range(2))
def unique(r,t,v,q):
    return all(f(z,v,q)[0]>f(r[t],v,q)[1] for j,z in r.items() if j!=t)
def run():
    old,R=load()
    m=[l[2] for l in old]
    assert max(sum(m[k:k+2000]) for k in range(777))==1777
    assert sum(m[777:2775])==sum(m[777:2776])==1776 and m[2776]==2
    assert old[2775][1]==25 and old[2776][1]==21
    v0=F(4,5)
    for v in [F(3,10),F(3,2)]:
        for q in (4000,7800):
            for k in (2772,2773,2774,2776):
                assert unique(R[k],old[k][1],v,q)
        for k in (2775,2776):
            r=R[k]
            # The price cancels in the average. All m=1 candidates are blocked.
            for t,row in r.items():
                if row[0]==1:
                    assert 2*f(row,v)[0]>f(r[21],v)[1]+f(r[25],v)[1]
    assert unique(R[2771],21,v0,7800)
    assert all(unique(r,old[k][1],v0,6811) for k,r in R.items())
    r=R[2776]
    assert unique(r,21,v0,0)
    assert unique(r,25,v0,13000)
    assert unique(r,24,F(38,25),14975)
    assert unique(r,21,v0,7800)
    assert unique({j:z for j,z in r.items() if z[0]<=1},24,v0,6811)
    C={j:f(z,v0) for j,z in r.items()}
    assert all(r[j][0]!=1 or C[j][0]>C[24][1] for j in r if j!=24)
    for j in [24,25]:
        assert r[j][2]+1<64*u
    assert r[24][3]+1<9000000*10**6<r[25][3]
    # Compare symbolic first-action changes. No counterfactual future is assumed.
    def gap(j,i):
        return C[j][0]-C[i][1],C[j][1]-C[i][0]
    l,h=gap(24,21),gap(25,21)
    assert F(23,10000)*6000000<l[0]<=l[1]<F(24,10000)*6000000
    assert F(40,10000)*6000000<h[0]<=h[1]<F(42,10000)*6000000
    print('admit 24, exclude 25:',[float(x/6000000) for x in l+h])
    # A critical v is a necessary condition from the two indicated comparisons.
    _,x,y,_=r[24];_,p0,t,_=r[25];_,s,w,_=r[21]
    num=2*x-p0-s;den=t+w-2*y
    assert min(num,den)>2
    vl,vh=F(num-2,den+2),F(num+2,den-2)
    print('critical v',float(vl),float(vh))
    assert F(151855428796,10**11)<vl<=vh<F(151855428797,10**11)
    # At equality, all other actions are strictly more expensive. ID 21 wins.
    def qcap(v):return tuple(600*(x-s+e+v*(y-w+e))/u for e in (-1,1))
    prices=[qcap(v)[i] for v in [vl,vh] for i in [0,1]]
    best=max(f(r[21],vh,max(prices)))
    assert all(f(z,vl,min(prices))[0]>best for j,z in r.items() if j not in (21,24,25))
    print('critical q',float(min(prices)),float(max(prices)))
    print('S23 prefix, budget, price box and pulse checks PASS')
if __name__=='__main__':run()
