"""Independent interval implementation of the reduced first-window model.
Only standard library. Closed enclosures, epsilon coordinates in units 1/(10000*H).
"""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache
from math import factorial

H=10**30
S=10000*H
X=417*H
Z=(0,0)
def scale(a,p,q=1):
    x,y=(a if p>=0 else a[::-1])
    return (x*p//q,-((-y*p)//q))
def times(a,b):
    w=[x*y for x in a for y in b]
    return min(w)//H,-(-max(w)//H)
def add(a,b):
    return a[0]+b[0],a[1]+b[1]
def sub(a,b):
    return a[0]-b[1],a[1]-b[0]
def total(seq):
    a=b=0
    for x,y in seq:
        a+=x
        b+=y
    return a,b
def square(a):
    l,r=a
    return (0 if l<=0<=r else min(l*l,r*r)//H,-(-max(l*l,r*r)//H))
def bound(a,b):
    return (int(a*H//1),-int((-b*H)//1))

def atan(q):
    a=sum(F((-1)**k,(2*k+1)*q**(2*k+1)) for k in range(32))
    return a,a+F(1,65*q**65)

u,v=atan(5)
w,y=atan(239)
PI=bound(16*u-4*y,16*v-4*w)
def sine(p):
    x=scale(PI,p,3000)
    assert max(map(abs,x))<3*H and H*3**60<factorial(60)
    term=res=x
    for j in range(2,60,2):
        term=scale(times(term,square(x)),-1,j*(j+1))
        res=add(res,term)
    return add(res,(-1,1))

@lru_cache(None)
def signal(k,grid=False):
    p,q=(816497,100) if grid else (200000000,2449491)
    return tuple(scale(sine(3*k+j),p,q) for j in (0,-2000,2000))

states=list(product((-1,0,1),repeat=3))
legal={s:[(sum(ds),t) for t,b in enumerate(states)
          if max(ds:=[abs(i-j) for i,j in zip(a,b)])<=1] for s,a in enumerate(states)}
def init():
    return (signal(0),Z,(Z,Z,Z),Z)

def inv(box):
    return bound(1/box[1],1/box[0])

def step(state,s,k,z=None,dual=False):
    # z=1/ell. Predictions always use z=1 and derivative zero.
    i,d,di,dd=state
    q=states[s]
    poles=[add((9000*j*H,)*2,scale(d,abs(j),2)) for j in q]
    mean=scale(total(poles),1,3)
    drive=[sub(sub(e,scale(a,1,10)),sub(p,mean)) for e,a,p in zip(signal(k,True),i,poles)]
    dy=None
    def change(a):
        return scale(a if z is None else times(a,z),1,1378)
    def neutral(c):
        return scale(total(v for j,v in zip(q,c) if not j),1,44)
    if dual:
        dp=[scale(dd,abs(j),2) for j in q]
        dm=scale(total(dp),1,3)
        db=[sub(sub(dm,r),scale(b,1,10)) for r,b in zip(dp,di)]
        dy=[add(add(v,change(h)),Z if z is None else scale(b,1,1378))
            for v,h,b in zip(di,db,drive)]
    return ([add(a,change(b)) for a,b in zip(i,drive)],sub(d,neutral(i)),
            dy,sub(dd,neutral(di)) if dual else None)

def scores(state,s,k,dual=False):
    pred=step(state,s,k,dual=dual)
    ref=signal(k+2)
    for m,t in legal[s]:
        i,d,di,dd=step(pred,t,k+1,dual=dual)
        e=[sub(a,b) for a,b in zip(i,ref)]
        I=total(square(a) for a in e)
        D=square(d)
        ok=2 if I[1]<=225*H and D[1]<=64*H else 0 if I[0]>225*H or D[0]>64*H else 1
        df=scale(add(total(times(v,h) for v,h in zip(e,di)),scale(times(d,dd),3)),2) if dual else None
        yield t,m,ok,add(I,scale(D,3)),df

def extend(row,k,z):
    state,s,l,r,word,path=row
    nxt=step(state,s,k,z)
    pool=list(scores(state,s,k))
    poss=[v for v in pool if v[2]]
    sure=[v for v in pool if v[2]==2]
    if not sure:
        upper=min(3*f[1]+5*m*H for t,m,_,f,_ in pool)
        for t,m,_,f,_ in pool:
            if 3*f[0]+5*m*H<=upper:
                yield nxt,t,l,r,word+str(m),path+(t,)
    if not poss:
        return
    lower=min(f[0] for _,_,_,f,_ in poss)
    upper=min([X]+[f[1] for _,_,_,f,_ in sure])
    for t,m,_,f,_ in poss:
        if any(j==m and g[1]<f[0] for _,j,_,g,_ in sure):
            continue
        a=max(l,f[0]-upper)
        b=min([r]+[g[1]-lower for _,j,_,g,_ in sure if j<m])
        # Retain both sides at a possible tie. Never use a tie as a witness.
        if a<=b:
            yield nxt,t,a,b,word+str(m),path+(t,)

def tree(box,n,lo=0,hi=X):
    z=inv(box)
    rows=[(init(),13,lo,hi,'',())]
    for k in range(n):
        rows=[c for r in rows for c in extend(r,k,z)]
        assert 0<len(rows)<50000
        yield [(l,r,w,p) for _,_,l,r,w,p in rows]

def runs(words,B):
    v=[False]+[sum(map(int,w))<=B for w in sorted(set(words),reverse=True)]
    return sum(a and not b for a,b in zip(v[1:],v))
