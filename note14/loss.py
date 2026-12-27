"""Frozen integer-price audit. g[j] = floor(1e9 * 6e6 * (F_j-min F)).
Assumes 0 iff an exact zero. A nonzero input encloses [g,g+1).
Uses only the standard library. Tested with CPython; assertions are required.
"""
from pathlib import Path
import sys,csv,gzip
D=10**9
if not __debug__:raise RuntimeError
def maximum(ms,length=2000):
    a=b=sum(ms[:length])
    for i in range(length,len(ms)):
        b+=ms[i]-ms[i-length]
        if b>a:a=b
    return a
def first(feas,hi,lo=-1):
    assert feas(hi)
    while hi-lo>1:
        t=(hi+lo)//2
        if feas(t):hi=t
        else:lo=t
    return hi
def mincap(H,B,n):
    # H[k,r] minimum loss at row k with m<=r. Row maximum m=3.
    values=sorted({0}|{v for h in H for v in h})
    def cost(x):
        return maximum([(a>x)+(b>x)+(c>x) for a,b,c in H],n)
    i=first(lambda j:cost(values[j])<=B,len(values)-1)
    assert i==0 or cost(values[i]-1)>B
    return values[i],cost(values[i])
def bounds(g):
    # Exposed class r iff a price fits the upper and lower inequalities.
    # Optimistic lower bounds allow all ties. Inner bounds require strict wins.
    inner=[];outer=[];ig=[]
    for r in range(4):
        lo=max([(0,1)]+[(g[r]-g[j]-1,j-r) for j in range(r+1,4)],key=lambda v:6*v[0]//v[1])
        hi=min([(10**25,1)]+[(g[j]-g[r]+1,r-j) for j in range(r)],key=lambda v:6*v[0]//v[1])
        if lo[0]*hi[1]<=hi[0]*lo[1]:outer.append(r)
        low=max([0]+[(6*(g[r]-g[j]+1))//(j-r) for j in range(r+1,4)])
        high=min([6*10**25]+[(6*(g[j]-g[r]-1))//(r-j) for j in range(r)])
        if low<high:inner.append(r)
        p=max([0]+[(g[r]-g[j]+1)//((j-r)*D)+1 for j in range(r+1,4)])
        if all(g[r]+1+r*p*D<g[j]+j*p*D for j in range(4) if j!=r):ig.append(r)
    assert 0 in ig and set(ig)<=set(inner)<=set(outer)
    return outer,inner,ig
def h(g,rset):
    return tuple(min(g[j] for j in rset if j<=r) for r in range(3))
def real_constant(G,B=1777,n=2000):
    # Lower/upper envelope of prices for m<=r. Units 1/(6*D).
    H=[tuple(max(0,min(max((g[i]-g[j])*(6//(j-i)) for j in range(r+1,4))
                          for i in range(r+1))) for r in range(3)) for g in G]
    p0,_=mincap(H,B,n)
    lo=max(0,p0-6);hi=p0+6
    # Any real feasible price is >= lo. Any price > hi is feasible.
    def cost(p):
        poss=[]
        for g in G:
            z=[6*v+t*p for t,v in enumerate(g)]
            top=min(z)+6
            pool=[t for t in range(4) if z[t]<=top]
            poss.append(pool)
        return poss
    left=cost(lo);right=cost(hi+1)
    lower=max(min(g[t] for t in pool) for g,pool in zip(G,left))
    upper=max(max(g[t] for t in pool) for g,pool in zip(G,right))
    # Enclose all possible class minima for every p in [lo,hi+1].
    # Optimistically allow these classes to be chosen independently.
    if lower!=upper:
        poss=[]
        for g in G:
            ceiling=min(6*v+(hi+1)*j for j,v in enumerate(g))+6
            poss.append([j for j,v in enumerate(g) if 6*v+lo*j<=ceiling])
        def ok(x):
            return maximum([min((j for j in pool if g[j]<=x),default=B+1)
                            for pool,g in zip(poss,G)],n)<=B
        if not ok(upper-1):lower=upper
    assert lower<=upper
    return lo,hi,lower,upper
def eval_rows(G,B=1777,n=2000):
    assert len(G)>=n and all(min(g)==0 and len(g)==4 for g in G)
    H=[];L=[];U=[];I=[];igmin=0
    for g in G:
        lower,upper,dig=bounds(g)
        assert min(g[r] for r in upper)==0
        igmin=max(igmin,min(g[r] for r in dig))
        H.append(h(g,range(4)));L.append(h(g,lower));U.append(h(g,upper));I.append(h(g,dig))
    # At m=3 the best class is reachable at p=0+ and must be in the sets.
    # For digital policies where this is false use the maximum-loss floor too.
    opt,Me=mincap(H,B,n)
    sup,_=mincap(L,B,n)
    strict,_=mincap(U,B,n)
    dig,_=mincap(I,B,n)
    dig=max(dig,igmin)
    assert opt<=sup<=strict<=dig
    def price(p,test=False):
        ms=[];peak=0
        inc=(0,p*D,2*p*D,3*p*D)
        for g in G:
            a,b,c,d=g
            z=[a,b+inc[1],c+inc[2],d+inc[3]]
            best=min(z);m=z.index(best)
            if test:assert all(t==m or z[t]>best+1 for t in range(4))
            ms.append(m)
            peak=max(peak,g[m])
        return maximum(ms,n),peak
    p=first(lambda p:price(p)[0]<=B,opt//D+2)
    M,gw=price(p,True)
    if p:assert price(p-1,True)[0]>B
    assert dig<=gw<=3*p*D and p<=opt//D+1
    # Can a single epsilon replay this entire integer price solution?
    top=min([10**25]+[min(g[:m]) for g in G if (m:=min(range(4),key=lambda j:g[j]+j*p*D))])
    tr=(gw+1<top)-(gw>top+1)
    unsupported=sum(h1!=h2 for h1,h2 in zip(H,L))
    pl,ph,wl,wh=real_constant(G,B,n)
    assert wl<=gw and wl<=wh
    return opt,Me,sup,strict,dig,p,M,gw,tr,unsupported,pl,ph,wl,min(wh,gw)
cols='epsFloor Me realLo realHi intHi p Mw priceFloor sameEps nUnsupported quoteLo quoteHi wRealLo wRealHi'.split()
def check():
    for z in (2,10,300,10000):
        G=[(3*z*D-2*D,4*z*D,z*D,0)]
        r=eval_rows(G,2,1)
        assert r[0]==z*D and r[2]==(3*z-2)*D and r[5]==z
    print('finite factor examples PASS')
if __name__=='__main__':check()
