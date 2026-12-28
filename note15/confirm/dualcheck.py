"""Independent directed integer interval propagation for NPC D2.
Only uses the project's exact starting snapshot; no project Python imports.
Pinned scale, step indexing, comparator, and finite request set in README.md.
"""
from fractions import Fraction as F
from itertools import product
from math import factorial, isqrt, gcd
from pathlib import Path
from functools import lru_cache
import csv,json,sys
if not __debug__: raise SystemExit('Assertions must be enabled')
here=Path(__file__).resolve().parent
candidates=[here/'seed.json',here.parent/'note6'/'seed.json',here.parent.parent/'note6'/'seed.json']
seed=next((p for p in candidates if p.is_file()),None)
if seed is None:raise FileNotFoundError('Copy note6/seed.json into this folder before running.')
snap=json.loads(seed.read_text())
S=10**52
SS=S*S
def decimal_bounds(a):
    n=a.numerator*S;d=a.denominator
    return n//d,-((-n)//d)
def centered(k):
    y=[F(float.fromhex(s)) for s in snap[k]]
    return tuple(decimal_bounds(t-sum(y)/3) for t in y)
x0,e0,r0=map(centered,['iabc','D2_eabc','iref'])
up,down=(F(float.fromhex(snap[k])) for k in ['upper','lower'])
V=decimal_bounds(up+down)
h0=decimal_bounds(up-down)
s0=snap['old']
states=list(product([-1,0,1],repeat=3))
mat=[]
def coeffs():
    p=F('3.141592653589793238462643383279502884197169399375105820974944592307816406')
    z=p+F(1,10**72)
    def pos(x,n,flag):
        return sum((-1)**k*x**(2*k+flag)/factorial(2*k+flag) for k in range(n))
    # bounds on sin(x) by alternating Taylor tails. p,z lie in (3,4).
    assert pos(p,60,1)>0 and pos(z,61,1)<0
    lo,hi=p/1000,z/1000
    c1=pos(hi,12,0);c2=pos(lo,13,0)
    rt=isqrt(3*S*S)
    s1=pos(lo,12,1)*S/(rt+1);s2=pos(hi,13,1)*S/rt
    return ((decimal_bounds(c1)[0],decimal_bounds(c2)[1]),(decimal_bounds(s1)[0],decimal_bounds(s2)[1]))
C,B=coeffs()
def rot(y):
    def mult(a,d):
        i,j=a;k,l=d
        return min(i*k,i*l),max(j*k,j*l)
    z=[]
    for j,t in enumerate(y):
        w,y1=y[j-1],y[(j+1)%3]
        a,b=mult(t,C);p,q=mult((w[0]-y1[1],w[1]-y1[0]),B)
        z.append(((a+p)//S,-((-b-q)//S)))
    return tuple(z)
@lru_cache(None)
def sources():
    e,r=e0,rot(r0);out=[]
    for _ in range(3970):
        en=rot(e);r=rot(r)
        out.append((e,en,r)); e=en
    return out
def prod(t,c):return (c*t[0],c*t[1]) if c>=0 else (c*t[1],c*t[0])
for s in states:
    u=[3*a-sum(s) for a in s];z=[3*abs(a)-sum(map(abs,s)) for a in s]
    mat.append(([(prod(V,-5*a),-5*b) for a,b in zip(u,z)], [j for j,x in enumerate(s) if x==0]))
allow=[[(a,sum(d)) for a,t in enumerate(states) if max(d:=[abs(i-j) for i,j in zip(s,t)])<=1] for s in states]
def step(x,h,s,e,e4):
    v,n=mat[s];k=41340*e4;j=k-3*10000
    y=[]
    for ((a,b),(r,t),((m,p),u)) in zip(x,e,v):
        g,l=prod(h,u)
        y.append(((a*j+(30*r+m+g)*10000)//k,
                   -((-b*j-(30*t+p+l)*10000)//k)))
    first=h[0]-(-(-sum(x[a][1] for a in n)//44))
    last=h[1]-(sum(x[a][0] for a in n)//44)
    return tuple(y),(first,last)
def square(x):
    l,r=x
    return (0 if l<=0<=r else min(l*l,r*r)),max(l*l,r*r)
def norm(x,ref):
    z=[square((a-u,b-t)) for (a,b),(t,u) in zip(x,ref)]
    return sum(u[0] for u in z),sum(u[1] for u in z)
def fixed(k):return F(k,10**6)
def ints(a,b):
    a,b=F(a),F(b)
    n=a.denominator*b.denominator//gcd(a.denominator,b.denominator)
    return (n,int(n*a),int(n*b))
def center(v6,q):
    return ints(fixed(v6),q)
def cells(x,h,s,e,ne,r):
    y,g=step(x,h,s,e,10000)
    out=[]
    for j,m in allow[s]:
        xx,hh=step(y,g,j,ne,10000)
        l,u=norm(xx,r);a,b=square(hh)
        out.append((j,m*SS,l*600,u*600,a*600,b*600))
    return out
def select(row,w):
    n,p,q=w
    return min(row,key=lambda x:(x[3]*n+x[5]*p+x[1]*q,x[0]))
def scaled(T):return T.numerator*10**12//T.denominator
def upper(T):return -scaled(-T)
def replay(v6,q,e4,vertices=(),trace=False):
    tests=[center(v6,q)]+[ints(a,b) for a,b in vertices]
    x,h,s=x0,h0,s0
    mw=list(snap['on']);peak=F(snap['peak_prior']);L=U=0
    best=[10**15]*len(tests)
    log=[]
    for k,(e,ne,r) in enumerate(sources(),30):
        row=cells(x,h,s,e,ne,r)
        a,m,_,u,_,d=select(row,tests[0])
        for j,n,z,_,w,_ in row:
            if j==a:continue
            for idx,(h1,i1,q1) in enumerate(tests):
                den=h1*600*SS
                g=(z-u)*h1+(w-d)*i1+(n-m)*q1
                if g<=0:
                    raise AssertionError((v6,q,e4,'failure',k,a,j,idx,g/den))
                if g*10**12<best[idx]*den:best[idx]=g*10**12//den
        x,h=step(x,h,s,e,e4);s=a
        y,f=step(x,h,s,ne,e4)
        assert max(map(abs,h))<=8*S and max(map(abs,f))<=8*S
        peak=max(peak,F(max(map(abs,h+f)),S))
        if k>=2000:
            l0,h0v=norm(y,r);L+=l0;U+=h0v
        mw.append(m//SS)
        if trace:log.append(a)
    assert len(mw)==4000
    ps=[0]
    for t in mw:ps.append(ps[-1]+t)
    M=max(a-b for a,b in zip(ps[2000:],ps))
    assert M<=1777
    um=upper(F(U,6000*SS)); lm=scaled(F(L,6000*SS))
    assert um-lm<=1
    return [v6,q,e4,lm,um,M,-(-peak.numerator*10**9//peak.denominator),min(best)],log
def original():
    l,r=fixed(1046755),fixed(1050133)
    a,b,c,d=7422,F(14847,2),F(118777,16),7424
    P,Q,T,W=(fixed(1047600),a),(fixed(1047830),b),(r,c),(l,b)
    return [(1047581,7423,7044,[(l,a),P,Q,W]),
        (1050000,7423,7048,[P,(r,a),T,Q]),
        (1050000,7424,7008,[W,Q,T,(r,d),(l,d)])]
cols='v6 q e4 low12 high12 maxM peakD9 min_gap12'.split()
def main():
    with (here/'independent.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(cols)
        for v6,q,e4,poly in original():
            ans,_=replay(v6,q,e4,poly)
            print(ans,flush=True)
            if e4==7048:assert ans[3:5]==[5131853413635,5131853413636]
            else:assert ans[3]>5131853413636
            w.writerow(ans)
if __name__=='__main__':main()
