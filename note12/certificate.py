"""Optimal certificates for a fixed write error. Standard library, Python 3.10+."""
from pathlib import Path
from math import inf,sqrt
from collections import deque
import csv,sys
from bisect import bisect_left
from itertools import accumulate,product
if not __debug__: raise RuntimeError('enable assertions')
root=Path(__file__).resolve().parent
def load(f):
    with f.open() as fp: rows=list(csv.DictReader(fp))
    L,R,H,S=([int(row[key]) for row in rows] for key in ('left','right','k','split'))
    assert all(x+1==y for x,y in zip(R,L[1:]))
    z=sorted((int(row['mseLo_e12']),int(row['mseHi_e12'])) for row in rows if not row['fail'])
    assert all(x[1]<y[0] for x,y in zip(z,z[1:])) # exact strict ranks in this table
    F=[inf if row['fail'] else int(row['mseHi_e12']) for row in rows]
    return L,R,[k-29 for k in H],[k-29 for k in S],F
def windows(L,R,F,r):
    # Yield consecutive ranges of centers having the same first/last leaf.
    assert 0<=2*r<=R[-1]-L[0]
    x=L[0]+r
    a=0;b=-1;d=deque()
    while x<=R[-1]-r:
        while R[a]<x-r:a+=1
        while b+1<len(R) and L[b+1]<=x+r:
            b+=1
            while d and F[d[-1]]<=F[b]:d.pop()
            d.append(b)
        while d[0]<a:d.popleft()
        y=min(R[a]+r,R[b]-r)
        assert x<=y
        yield F[d[0]],x,y,a,b
        x=y+1
def cost(indices,H,S):
    tot=prev=0
    for z,i in enumerate(indices):
        tot+=H[i]-(min(S[prev+1:i+1]) if z else 0)
        prev=i
    return len(indices),tot
def solve(tab,r,work=False):
    L,R,H,S,F=tab
    n=len(F); assert S[0]==0
    assert all(0<=S[j]<=min(H[j-1],H[j]) for j in range(1,n))
    win=list(windows(L,R,F,r))
    t=min(win)[0]
    assert all(v>=0 for v in F)
    # Integer scalarization with a proven larger radix than either secondary sum.
    radix=1+n+sum(H)
    alpha,beta=(1,radix) if work else (radix,1)
    high=[i for i,v in enumerate(F) if v>=t]
    def left_dp(l,u,h,s,hi):
        # DP ends on a blocking leaf i. For an upper witness starting at a,
        # use an incoming edge from a blocker ending BEFORE a.
        dp={}; parent={}
        def incoming(a,f):
            stop=l[f]-2*r-1
            if stop<l[0]:return 0,-1
            shared=inf; end=a;opt=(inf,-1)
            z=bisect_left(hi,a)
            for p in range(z-1,-1,-1):
                i=hi[p]
                if u[i]<stop:break
                shared=min(shared,min(s[i+1:end+1]))
                end=i
                opt=min(opt,(dp[i]-beta*shared,i))
            return opt
        for i in hi:
            v,j=incoming(i,i)
            dp[i]=v+alpha+beta*h[i];parent[i]=j
        def path(j):
            while j>=0:
                yield j;j=parent[j]
        return incoming,path,dp
    left,before,dp=left_dp(L,R,H,S,high)
    if t==0:
        # Nonnegativity proves the lower bound without any blocking leaf.
        # A single complete zero window is necessary and sufficient.
        def option(x,a,b):
            count,nodes=cost(range(a,b+1),H,S)
            return alpha*count+beta*nodes,x,a,b
        v,center,a,b=min(option(x,a,b) for z,x,_,a,b in win if z==0)
        chosen=list(range(a,b+1))
    elif t==inf:
        v,end=min((dp[i],i) for i in high if R[i]+r>=R[-1]-r)
        chosen=sorted(before(end)); center=None
    else:
        right,after,_=left_dp([-x for x in R[::-1]],[-x for x in L[::-1]],H[::-1],
                              [0]+S[:0:-1],[n-1-i for i in high[::-1]])
        prefixes=list(accumulate((h-s for h,s in zip(H,S)),initial=0))
        best=(inf,)
        for val,x,y,a,b in win:
            if val!=t:continue
            f=high[bisect_left(high,a)];g=high[bisect_left(high,b+1)-1]
            assert a<=f<=g<=b
            vl,i=left(a,f)
            vr,j=right(n-1-b,n-1-g)
            middle=alpha*(b-a+1)+beta*(prefixes[b+1]-prefixes[a]+S[a])
            best=min(best,(vl+vr+middle,x,i,j,a,b))
        v,center,i,j,a,b=best
        chosen=sorted([*before(i),*range(a,b+1),*(n-1-u for u in after(j))])
    pair=cost(chosen,H,S)
    assert alpha*pair[0]+beta*pair[1]==v<inf
    assert len(set(chosen))==len(chosen)
    # Unknown entries may all be excellent for the lower bound, or all fail for the upper.
    lo=[0]*n;up=[inf]*n
    for i in chosen:lo[i]=up[i]=F[i]
    assert min(windows(L,R,lo,r))[0]==min(windows(L,R,up,r))[0]==t
    if center is not None:assert max(up[i] for i in range(n) if R[i]>=center-r and L[i]<=center+r)==t
    return t,center,pair,chosen
def brute(tab,r):
    L,R,H,S,F=tab
    g=[(i,j) for _,_,_,i,j in windows(L,R,F,r)]
    t=min(max(F[i:j+1]) for i,j in g)
    opts=[]
    for mask in range(1<<len(L)):
        c=[i for i in range(len(L)) if mask>>i&1]
        if t>0 and not all(any(a<=i<=b and F[i]>=t for i in c) for a,b in g):continue
        if t<inf and not any(all(i in c and F[i]<=t for i in range(a,b+1)) for a,b in g):continue
        # Separate counts of occupied nodes, split depth = number of common scores.
        work=0
        for depth in range(1,max(H)+1):
            group=0; seen=set()
            for i in range(len(L)):
                if S[i]<depth:group+=1
                if i in c and H[i]>=depth:seen.add(group)
            work+=len(seen)
        opts.append((len(c),work))
    assert solve(tab,r)[2]==min(opts)
    assert solve(tab,r,True)[2]==min(opts,key=lambda z:z[::-1])
def test():
    assert solve(([0,1],[0,1],[2,2],[0,1],[0,1]),0)==(0,0,(1,2),[0])
    count=0
    for n in range(1,7):
        for widths in ([1]*n,[1+i%3 for i in range(n)]):
            R=list(accumulate(widths));L=[1]+[i+1 for i in R[:-1]]
            for H,S in [([5]*n,[0]+[1+i%4 for i in range(n-1)]),
                        ([2+i%3 for i in range(n)],[0]+[1+i%2 for i in range(n-1)])]:
                for F in product((1,2,inf),repeat=n):
                    for r in range((R[-1]+1)//2):
                        brute((L,R,H,S,F),r);count+=1
    print('brute checks',count)
def report():
    for path in sorted(root.glob('v*_4000_7800.csv')):
        v=int(path.name[1:].split('_')[0])
        tab=load(path)
        for r in (0,1,2,5,10,25,50,100,200,500):
            t,c,(q,k),_=solve(tab,r)
            t1,c1,(q1,k1),_=solve(tab,r,True)
            assert t1==t and q<=q1 and k>=k1
            print(v,r,round(sqrt(t/1e12),8),c,q,k,c1,q1,k1)
if __name__=='__main__':
    if 'test' in sys.argv:test()
    else:report()
