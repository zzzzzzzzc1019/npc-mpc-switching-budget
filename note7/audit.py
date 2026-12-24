"""Second implementation, needs only the original note6 seed. Integer enclosure scale 2^160.
No imports of the first round engine. Python >=3.10 with assertions."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import isqrt, factorial
from collections import Counter
import json,csv,sys
if not __debug__:raise RuntimeError("Use normal Python, no -O")
base=Path(__file__).resolve().parent
out=base/'generated'
out.mkdir(exist_ok=True)
S=2**160
D=10000*S
def box(q):
    q=F(q)*S
    return q.numerator//q.denominator,-(-q.numerator//q.denominator)
def div(lo,hi,n):return lo//n,-(-hi//n)
def mul(a,b):
    x,y=a;p,q=b
    z=[x*p,x*q,y*p,y*q]
    return div(min(z),max(z),S)
def plus(a,b):return a[0]+b[0],a[1]+b[1]
def minus(a,b):return a[0]-b[1],a[1]-b[0]
def sq(a):
    x,y=a
    return div(0 if x<=0<=y else min(x*x,y*y),max(x*x,y*y),S)
def trig():
    # pi/4 = atan(1/2) + atan(1/3). 100 terms lower, 101 upper.
    def at(b):
        a=sum(F((-1)**i,(2*i+1)*b**(2*i+1)) for i in range(100))
        return a,a+F(1,201*b**201)
    p,q=at(2);r,s=at(3)
    l=F(box((p+r)/250)[0],S);u=F(box((q+s)/250)[1],S)
    assert 0<l<u<F(1,100)
    def T(x,j,n):return sum((-1)**k*x**(2*k+j)/factorial(2*k+j) for k in range(n))
    a=isqrt(S*S//3)
    return (box(T(u,0,12))[0],box(T(l,0,13))[1]),mul((a,a+1),(box(T(l,1,12))[0],box(T(u,1,13))[1]))
C,B=trig()
def rot(x):
    return [plus(mul(C,x[j]),mul(B,minus(x[j-1],x[(j+1)%3]))) for j in range(3)]
z=json.loads((base.parent/'note6'/'seed.json').read_text())
def val(x):return F(float.fromhex(z[x]))
def abc(name):
    x=[F(float.fromhex(a)) for a in z[name]]
    return [box(v-sum(x)/3) for v in x]
V=box(val('upper')+val('lower'))
i0=abc('iabc');d0=box(val('upper')-val('lower'))
initial=(i0,d0,z['old'])
def sequence():
    e=abc('D2_eabc');r=rot(abc('iref'))
    for j in range(30,4000):
        n=rot(e);r=rot(r)
        yield e,n,r
        e=n
E=list(sequence())
A=list(product([-1,0,1],repeat=3))
leg=[[(t,sum(abs(a-b) for a,b in zip(u,w))) for t,w in enumerate(A) if all(abs(a-b)<=1 for a,b in zip(u,w))] for u in A]
def terms(s):
    c=sum(s);f=sum(map(abs,s))
    return [(3*x-c,3*abs(x)-f) for x in s]
pole=[terms(s) for s in A]
# With zero three-phase sum, all clamped gives zero NP current exactly.
npidx=[[j for j,x in enumerate(s) if x==0] if any(s) else [] for s in A]
def neutral(i,d,t):
    a,b=d
    for k in npidx[t]:
        a0,b0=i[k]
        a,b=a-b0//44-(b0%44!=0),b-a0//44
    return a,b
def advance(i,d,s,e,p=1,q=1):
    # p/q = physical L/nominal L. Pole minus mean = (a V + b d)/6.
    den=41340*p; outi=[]
    for (x,y),(u,v),(a,b) in zip(i,e,pole[s]):
        aa,bb=sorted([a*V[0],a*V[1]])
        cc,dd=sorted([b*d[0],b*d[1]])
        outi.append(div((den-3*q)*x+q*(30*u-5*(bb+dd)),(den-3*q)*y+q*(30*v-5*(aa+cc)),den))
    return outi
def steps(state,j,ratio,target=None):
    i,d,s=state
    e,n,r=E[j-30]
    f=neutral(i,d,s)
    u=advance(i,d,s,e)
    real=advance(i,d,s,e,ratio.numerator,ratio.denominator)
    groups={}
    zero=min((m,t) for t,m in leg[s] if t in (0,13,26))
    for t,m in leg[s]:
        # The centered dynamics preserve sum(i)=0 exactly. All legal zero
        # vectors tie in I and D, even across switching-cost classes.
        if t in (0,13,26) and (m,t)!=zero:continue
        h=neutral(u,f,t)
        pred=advance(u,f,t,n)
        l,b=sq(h);l*=2;b*=2
        for x,y in zip(pred,r):
            p,q=sq(minus(x,y));l+=5*p;b+=5*q
        groups.setdefault(m,[]).append((l,b,t))
    if target is not None:
        m,x,y=next((m,x,y) for m,row in groups.items() for x,y,t in row if t==target)
        assert all(y<a for a,b,s0 in groups[m] if s0!=target),(j,target,'same group')
        low=min(a for row in groups.values() for a,_,_ in row)
        high=min(b for row in groups.values() for _,b,_ in row)
        cl=min((a for k,row in groups.items() if k<m for a,_,_ in row),default=high+5*D)
        cu=min((b for k,row in groups.items() if k<m for a,b,_ in row),default=high+5*D)
        yield target,m,(max(0,x-high),cu-low),(max(0,y-low),cl-high),None,None
        return
    # Best in each cost class. Resolve exact score ties by action index.
    leaders=[]
    for m,row in sorted(groups.items()):
        x,y,t=min(row)
        # overlapping irrelevant ties are not silently decided
        assert all(y<a for a,b,s0 in row if s0!=t),(j,t,row)
        leaders.append((m,x,y,t))
    low=min(x for m,x,y,t in leaders);high=min(y for m,x,y,t in leaders)
    cl=cu=high+5*D  # no cheaper group yet; cap at >=1, search is below 0.002
    for m,x,y,t in leaders:
        # units of 5D; [lo,hi) encloses exact action interval, [a,b) is inner
        lo=max(0,x-high);hi=cu-low
        a=max(0,y-low);b=cl-high
        if lo<hi:
            yield t,m,(lo,hi),(a,b),(real,f,t),neutral(real,f,t)
        cl=min(cl,x);cu=min(cu,y)
def intersect(a,b):
    if a is None:return None
    l=max(a[0],b[0]);u=min(a[1],b[1])
    return (l,u) if l<u else None
def dp(old,band):
    # Last value feasible with AT MOST h changes: continue, or reset after h-1.
    return tuple(band if h and old[h-1] is not None else intersect(v,band) for h,v in enumerate(old))
def ticks(x):
    t=F(x)*5*D
    return t.numerator//t.denominator
def scaleout(x):return x/(5*D)
def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def unroll(ptr):
    r=[]
    while ptr is not None:
        ptr,entry=ptr;r.append(entry)
    return r[::-1]
def assess(ell,rad,H,name,limit=None,limit_at=None):
    ratio=F(ell);delta=F(rad)/10**9
    L=F('.001522')-delta;U=F('.001524')+delta
    Q=(ticks(L),ticks(U)+1)
    f=neutral(i0,d0,z['old'])
    assert max(-f[0],f[1])<=8*S and len(z['on'])==30
    peak=max(-f[0],f[1],box(F(z['peak_prior']))[1])
    live=[(initial,bytes(z['on']),sum(z['on']),0,peak,(Q,)*((H or 0)+1),None)]
    terms=[];nodes=0;win=[];rows=[]
    for j in range(30,4000):
        nxt=[]
        for state,ms,c,w,peak,old,ptr in live:
            nodes+=1
            for t,m,outer,inner,st,y in steps(state,j,ratio):
                b=intersect(outer,Q)
                if not b:continue
                if limit and (limit_at is None or limit_at==j):
                    b=intersect(b,(Q[0],ticks(limit)+1))
                    if not b:continue
                q=dp(old,b) if H is not None else (b,)
                n=c+m-(ms[j-2000] if j>=2000 else 0)
                worst=max(w,n) if j>=1999 else 0
                a=max(peak,y[1],-y[0])
                assert a<=8*S or max(y[0],-y[1])>8*S
                why='D' if a>8*S else 'M' if worst>1777 else 'K' if H is not None and not q[H] else 'pass' if j==3999 else ''
                record=(ptr,(j,t,m,outer,inner))
                if not why:nxt.append((st,ms+bytes([m]),n,worst,a,q,record))
                else:
                    k=next((i for i,v in enumerate(q) if v),H+1) if H is not None else ''
                    terms.append(dict(k=j,label=why,K_min_or_cut=k,peakUpper=a/S,maxComplete=worst))
                    if why=='pass':
                        trace=unroll(record);win.append(trace)
                        for jj,tt,mm,(l,u),(left,right) in trace:
                            rows.append(dict(word=len(win),j=jj,t=tt,m=mm,outerL=l,outerU=u,innerL=left,innerU=right))
        live=nxt
        if not live:break
        if nodes>120000:raise RuntimeError((j,nodes))
    assert not live and terms
    save(name+'_paths',terms)
    if rows:save(name+'_bands',rows)
    print(name,nodes,Counter(a['label'] for a in terms),max(a['k'] for a in terms),flush=True)
    return win
