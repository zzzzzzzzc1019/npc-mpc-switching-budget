"""B1 / E3: independent interval audit of the minimum number of parameter changes.
Python 3.10+, standard library only.  python -B audit_k2.py [--full] [--interventions]
No MAT files, polygon clipping or prior controller output are used. The input file is
the constructed *past* word, not a future path. Action IDs are zero based.
Scope: exact real reduced nominal model, total Vdc fixed, deterministic, Ts=10 us,
adjacent levels, 3-wire, delay compensated. The cross-boundary budget uses the
1999 transitions of the supplied past. The current test uses new full windows.
"""
import sys, hashlib, math, itertools, argparse
from pathlib import Path
from fractions import Fraction as Fr
from collections import deque
if not __debug__:
    raise RuntimeError("Run with assertions enabled")
Q = 10**27
D = 10000*Q*Q   # denominator of scores; h = 10000*epsilon
A = list(itertools.product((-1,0,1),repeat=3))
legs = [[(j,sum(abs(x-y) for x,y in zip(s,t))) for j,t in enumerate(A)
         if all(abs(x-y)<=1 for x,y in zip(s,t))] for s in A]
hist = list(map(int,Path(__file__).with_name('k2_history.txt').read_text().split()))
assert len(hist)==2000 and hashlib.sha256(bytes(hist)).hexdigest()=='af4e384e85cb60a1bedf398581f6f7f25621567ec2ba3dc6af535ab1f7a83555'
past = [dict(legs[a])[b] for a,b in zip(hist,hist[1:])]
assert sum(past)==1776 and past[0]==0 and hist[-1]==15
x0 = (68*Q,18*Q//10,-7994*Q//1000)
def abc(x):
    return (x[0],x[1],-x[0]-x[1])
def atan_bounds(m):
    s=sum((Fr((-1)**i,(2*i+1)*m**(2*i+1)) for i in range(46)),Fr())
    return s,s+Fr(1,93*m**93)
def grid():
    # Machin formula, directed positive interval products and alternating remainder.
    a,b=atan_bounds(5); c,d=atan_bounds(239)
    S=10**50
    pi0=int((16*a-4*d)*S); pi1=int((16*b-4*c)*S)+1
    amp=math.isqrt(200000000*S*S//3)
    co=[]
    for j in range(1501):
        x=j*pi0//3000; y=(j*pi1+2999)//3000
        ll=uu=l=u=S
        for k in range(1,31):
            den=(2*k-1)*(2*k)*S*S
            l=l*x*x//den;u=(u*y*y+den-1)//den
            if k%2: ll-=u; uu-=l
            else: ll+=l; uu+=u
        ll-=1 # next term < 1/S, including the unsquared scale S
        p=min(ll*amp,ll*(amp+1))*Q//(S*S)
        q=max(uu*amp,uu*(amp+1))*Q//(S*S)+1
        assert q-p<=2
        co.append((p+q)//2)
    def cosj(i):
        j=abs((i+3000)%6000-3000)
        return co[j] if j<=1500 else -co[3000-j]
    return [(cosj(3*t),cosj(3*t-2000),cosj(3*t+2000)) for t in range(2000)]
E=grid()

# Uniform error argument. In energy coordinates (i,sqrt(44/2756)*d), the
# linear part is [(1-1/13780)I,-b;b',1], ||b||^2<=2/(3*2756*44).
# Thus ||A||<=1.000003 and ||inverse A||<=1.0001. The zero-sum third
# current is reconstructed. Each rounded forward residual is <100/Q in
# this norm (including voltage errors). Inverse residuals are checked below.
# Sum over <=100000 steps < 2e7/Q, so 10^-15 per state coordinate is ample.
R=Q//10**15
def step(x,s,t):
    j,k,d=x
    w=A[s];u=[18000*Q*r+d*abs(r) for r in w];g=E[t%2000]
    n=sum(u)
    return (j+(30*g[0]-3*j-15*u[0]+5*n)//41340,
            k+(30*g[1]-3*k-15*u[1]+5*n)//41340,
            d-sum(v for r,v in zip(w,abc(x)) if not r)//44)
def backwards(y,s,t):
    z=y
    for _ in range(20):
        a=step(z,s,t)
        z=tuple(c+b-d for c,b,d in zip(z,y,a))
    assert max(abs(c-b) for c,b in zip(step(z,s,t),y))<=5
    return z
def check_past():
    z=x0;peak=0
    for k in range(1,2001):
        z=backwards(z,hist[-k],160-k)
        peak=max(peak,abs(z[2])+R)
    assert peak<8*Q
    print('past initial triple',tuple(i/Q for i in z),'max |d| upper',peak/Q,
          'm',sum(past),'pre-latch',tuple(i/Q for i in backwards(x0,15,159)))
def score(y,t):
    g=E[(t+1)%2000];i=abc(y)
    a,b,c=(abs(100*r-q) for r,q in zip(i,g))
    f=a*a+b*b+c*c;h=100*abs(y[2])
    # R applies to all three currents, d and to the trigonometric grid.
    d=101*R; w=2*d*(a+b+c)+3*d*d
    return (f-w,f+w,h*h-2*d*h-d*d,(h+d)**2)
def options(x,j,t):
    return {s:(m,y,score(y,t)) for s,m in legs[j] for y in (step(x,s,t),)}
def inspect():
    a=options(x0,15,160)
    assert set(j for j,(m,y,f) in a.items() if m<=1 and abs(y[2])-R<=8*Q)=={6,16,24}
    for j in (6,24): assert abs(step(a[j][1],j,161)[2])+R<8*Q
    assert abs(step(a[16][1],16,161)[2])-R>8*Q
    # 6 and 24 have exactly the same Y (no leg connected to neutral).
    assert not any(0 in A[i] for i in (6,24))
    assert a[6][2][0]>a[24][2][1]
    _,X16,Y16,_=a[16][2];X24,_,Y24,_=a[24][2];r=a[24][2]
    hi=Fr(X16-X24,Y24-a[16][2][3])
    l,p=a[15][2],a[25][2]
    low=Fr(2*X24-l[1]-p[1],l[3]+p[3]-2*Y24)
    assert 0<hi<Fr(12,5)<low and 2*r[3]<l[2]+p[2]
    print('W must have v >=',float(low),'AND <=',float(hi))
    b=options(a[24][1],24,161)
    for v in (0,Fr(12,5)):
        upper=l[1]+v*l[3]-min(f[0]+v*f[2] for _,_,f in a.values())
        f,g=b[24][2],b[22][2]
        lower=f[0]-g[1]+v*(f[2]-g[3])
        assert upper<lower
        print('constant h contradiction',float(v),float(upper/D),float(lower/D))
    return a

# h >= c+s*v or h <= c+s*v, stored as (s,c). No cap on either v or h.
# One-dimensional Fourier-Motzkin, exact rational v, None means +infinity.
# The closed relaxation retains both sides at all ties.
def shrink(p,q,s,c): # s*v+c <= 0
    if s>0:
        if s*p.numerator+c*p.denominator>0: return None
        if q is None or s*q.numerator+c*q.denominator>0:q=Fr(-c,s)
    elif s<0:
        if q is not None and s*q.numerator+c*q.denominator>0:return None
        if s*p.numerator+c*p.denominator>0:p=Fr(-c,s)
    elif c>0:return None
    return p,q
def dominates(u,v,p,q):
    s,c=u[0]-v[0],u[1]-v[1]
    return s*p.numerator+c*p.denominator<=0 and (s<=0 or
            (q is not None and s*q.numerator+c*q.denominator<=0))
def extend(dom,same=(),lower=(),upper=()):
    p,q,low,up=dom
    for s,c in same:
        b=shrink(p,q,s,c)
        if b is None:return None
        p,q=b
    for i in lower:
        if any(dominates(i,j,p,q) for j in low):continue
        for j in up:
            b=shrink(p,q,i[0]-j[0],i[1]-j[1])
            if b is None:return None
            p,q=b
        low=tuple(j for j in low if not dominates(j,i,p,q))+(i,)
    for j in upper:
        if any(dominates(i,j,p,q) for i in up):continue
        for i in low:
            b=shrink(p,q,i[0]-j[0],i[1]-j[1])
            if b is None:return None
            p,q=b
        up=tuple(i for i in up if not dominates(j,i,p,q))+(j,)
    return p,q,low,up
ROOT=(Fr(0),None,((0,0),),())
def wins(dom,rows,a):
    n,_,r=rows[a]
    def le(f,g):return (f[2]-g[3],f[0]-g[1])
    def ge(f,g):return (f[3]-g[2],f[1]-g[0])
    if n==0:
        out=extend(dom,lower=(le(r,f) for c,(_,_,f) in rows.items() if c!=a))
        if out is not None:yield out
        return
    same=[le(r,f) for c,(m,_,f) in rows.items() if m==n and c!=a]
    start=extend(dom,same)
    if start is None:return
    for b,(m,_,g) in rows.items():
        if m<n: continue
        # b is a possible minimum of F. Exclude every smaller count.
        out=extend(start,(le(g,f) for c,(_,_,f) in rows.items() if c!=b),
                   [le(r,g)],(ge(f,g) for k,_,f in rows.values() if k<n))
        if out is not None:yield out
def lowerproof(ceiling,first=24,late=False):
    # Cases with <=1 parameter change: must change at k=1. First two
    # actions forced to be 24,24. There is no future budget cut after k=1.
    rows=options(x0,15,160)
    _,z,f=rows[first]
    rr=options(z,first,161)
    _,y,g=rr[first]
    init=list(wins(ROOT,rows,first)) if late else list(wins(ROOT,rr,first))
    assert init
    todo=[(2,y,first,f[0]+g[0],q) for q in init]
    nodes=deep=cut_d=cut_s=0; best=None
    while todo:
        k,x,j,total,reg=todo.pop()
        assert k<2000,('unresolved',k,j,reg)
        deep=max(deep,k);nodes+=1
        rows=options(x,j,k+160)
        for a,(_,z,f) in rows.items():
            for w in wins(reg,rows,a):
                if abs(z[2])-R>8*Q:
                    cut_d+=1;continue
                loss=total+f[0]
                if loss>ceiling*D:
                    cut_s+=1;best=loss if best is None else min(best,loss)
                else:todo.append((k+1,z,a,loss,w))
    assert cut_s+cut_d>0
    print('excluded all tails, threshold, first, override2, nodes, last k, D, SSE, min cutoff',
          ceiling,first,late,nodes,deep,cut_d,cut_s,best/D if best else None,flush=True)

def positive(H=100000):
    x=x0;j=15;v=829516;K=1000000
    energy=0;errors=deque();M=sum(past);mqueue=deque(past)
    peak=0;worst=0;cross=active=0;ids=[];margin=None
    # Certified subintervals at fixed v for a NEW, explicitly bounded
    # demonstration domain 0<=h<200. Not used in the unbounded lower proof.
    block=[[0,200*D*K] for _ in range(3)]
    ca_lo,ca_hi,ca_q,ca_k=0,200*D*K,None,0
    for k in range(H):
        t=160+k
        rows=options(x,j,t)
        h=(48 if k==0 else 125 if k==1 else 14)*D*K
        bounds={a:(f[0]*K+f[2]*v,f[1]*K+f[3]*v) for a,(_,_,f) in rows.items()}
        a0=min(low for low,high in bounds.values());a1=min(high for low,high in bounds.values())
        # Independent on-visited-state action check for the other two
        # (K,I) witnesses. Both modify the raw action at k=1 and only
        # the constant schedule also modifies it at k=0. Thereafter the
        # policy and actual states are identical to the two-change witness.
        if k<2:
            h0=14*D*K
            raw=min((m,bounds[a][0],a) for a,(m,_,_) in rows.items()
                    if bounds[a][1]<=a0+h0)[2]
            assert raw!=24
            for a,(m,_,_) in rows.items():
                if m<rows[raw][0]: assert bounds[a][0]>a1+h0
                if m==rows[raw][0] and a!=raw: assert bounds[a][0]>bounds[raw][1]
            print('constant h=14, k, raw, override',k,raw,24)
        chosen=min((m,bounds[a][0],a) for a,(m,_,_) in rows.items() if bounds[a][1]<=a0+h)[2]
        n,x,f=rows[chosen];low,high=bounds[chosen]
        lo=max(0,high-a0)
        hi=min([200*D*K]+[bounds[a][0]-a1 for a,(m,_,_) in rows.items() if m<n])
        p=block[min(k,2)];p[0]=max(p[0],lo);p[1]=min(p[1],hi)
        assert p[0]<=h<p[1]
        ca_lo=max(ca_lo,lo);ca_hi=min(ca_hi,hi)
        if ca_hi-ca_lo<D*K//1000:ca_lo,ca_hi=lo,hi
        assert ca_hi-ca_lo>=D*K//1000
        if ca_q is None or not (2*lo<=ca_q<2*hi):
            ca_k+=int(ca_q is not None);ca_q=ca_lo+ca_hi
        gaps=[a0+h-high]
        for a,(m,_,_) in rows.items():
            if m<n:gaps.append(bounds[a][0]-a1-h)
            if m==n and a!=chosen:gaps.append(bounds[a][0]-high)
        assert min(gaps)>0,('tie or precision',k)
        margin=min(gaps) if margin is None else min(margin,min(gaps))
        M+=n;mqueue.append(n);cross=max(cross,M)
        if k>=1999:active=max(active,M)
        M-=mqueue.popleft();ids.append(chosen);j=chosen
        peak=max(peak,abs(x[2])+R)
        errors.append(f[1]);energy+=f[1]
        if len(errors)>2000:energy-=errors.popleft()
        if k>=1999:worst=max(worst,energy)
        if k+1 in (4000,H):
            assert all(q-p>=D*K//1000 for p,q in block)
            assert block[2][0]*100000<=1399966*D*K and block[2][1]*100000>1400081*D*K
            print('h block enclosures (inner), width, greedy midpoint updates',[(p/(D*K),q/(D*K),(q-p)/(D*K)) for p,q in block],ca_k)
            print('H, cross, post, D_ub, Rworst_ub, minimum margin, command SHA256',
                  k+1,cross,active,peak/Q,math.sqrt(worst/(6000*D)),margin/(D*K),
                  hashlib.sha256(bytes(ids)).hexdigest(),flush=True)
    assert ids[:2]==[24,24] and cross<=1777 and peak<=8*Q and worst*625<1296*6000*D
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full',action='store_true',help='check 100000 actions and the 3 A exclusion')
    p.add_argument('--interventions',action='store_true',help='also exclude constant E3 with only one override at 1.5 A')
    args=p.parse_args()
    check_past();inspect()
    lowerproof(54000 if args.full else 13500)
    positive(100000 if args.full else 4000)
    if args.interventions:
        lowerproof(13500,6)
        lowerproof(13500,24,late=True)
    print('All selected checks passed. Reduced nominal model only.')
