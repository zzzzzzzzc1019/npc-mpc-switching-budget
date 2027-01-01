"""Exact finite sanity test. Python 3.10+, standard library. No plant or MAT files."""
from itertools import product
from functools import lru_cache
# nodes root 0, children 1,2, leaves 3,...,6. Bitsets representing {0,1}.
# A cut is indexed by its child node. Costs are maxima over root-to-leaf paths.
P=[(0,1,3),(0,1,4),(0,2,5),(0,2,6)]
def peak(mask):
    return max(sum((mask>>i)&1 for i in p) for p in P)
cost=[peak(m) for m in range(128)]
forbidden=lambda a:sum(1<<i for i,m in enumerate(a) if m==0)
def cross(cut,i,j):
    while i!=j:
        if i<j:i,j=j,i
        if cut>>i&1:return True
        i=(i-1)//2
    return False
pairs=list((i,j) for i in range(7) for j in range(i))
open_pairs=[sum((1<<a) for a,(i,j) in enumerate(pairs) if not cross(c,i,j)) for c in range(0,128,2)]
adj=[sum(1<<a for a,edge in enumerate(pairs) if i in edge) for i in range(7)]
@lru_cache(None)
def cover(edges,forced):
    if not edges:return cost[forced]
    i,j=pairs[(edges&-edges).bit_length()-1]
    return min(cover(edges&~adj[i],forced|1<<i),cover(edges&~adj[j],forced|1<<j))
def via_conflicts(a):
    forced=forbidden(a)
    conflict=sum(1<<t for t,(i,j) in enumerate(pairs) if {a[i],a[j]}=={1,2})
    out=[3,3,3]
    for t,c in enumerate(open_pairs):
        b=cost[t*2]
        if out[b]>cost[forced]:
            out[b]=min(out[b],cover(conflict&c,forced))
    return tuple(min(out[:j+1]) for j in range(3))
labels=[(q,cost[sum(1<<i for i in range(1,7) if (q>>i^q>>((i-1)//2))&1)]) for q in range(128)]
def direct(a):
    need0=sum(1<<i for i,x in enumerate(a) if not x&2)
    need1=sum(1<<i for i,x in enumerate(a) if not x&1)
    out=[3,3,3]
    for q,b in labels:
        out[b]=min(out[b],cost[(need0&q)|(need1&~q)])
    return tuple(min(out[:j+1]) for j in range(3))
def dp(a):
    def value(i,last,k):
        def attempt(q):
            b=k-int(i!=0 and q!=last)
            if b<0:return 9
            return int(not (a[i]>>q&1))+(max(value(2*i+1,q,b),value(2*i+2,q,b)) if i<3 else 0)
        return min(attempt(0),attempt(1))
    return tuple(value(0,0,k) for k in range(3))

@lru_cache(None)
def game(size,width,remaining,k,old):
    # All nested contiguous subrequests with >=width codes, including a wait.
    # old=-1 means outside the current request. A new code may be chosen
    # inside it. A move to a new outside code is dominated by moving inside.
    if remaining==0:return 0
    worst=0
    for length in range(width,size+1):
        for start in range(size-length+1):
            q=old-start if start<=old<start+length else -1
            best=int(q<0)+game(length,width,remaining-1,k,q)
            if k:
                for p in range(length):
                    if p!=q:best=min(best,game(length,width,remaining-1,k-1,p))
            worst=max(best,worst)
    return worst
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    n=0; gap=0
    for a in product(range(4),repeat=7):
        I=direct(a)
        assert I==dp(a)==via_conflicts(a)
        u=cost[forbidden(a)]
        assert I[-1]==u and I[-1]<=max(u,I[0]-1)
        pathwise=max(min(sum(not (a[i]>>q&1) for i in p) for q in (0,1)) for p in P)
        assert pathwise<=I[0]
        gap+=int(pathwise<I[0]); n+=1
    print('trees, mismatches, strict pathwise gaps K=0:',n,0,gap)
    for r in range(1,8):
        H=2*r+1
        best=[H]*H
        for q in product((0,1),repeat=H):
            k=sum(x!=y for x,y in zip(q,q[1:]))
            best[k]=min(best[k],sum(x!=i%2 for i,x in enumerate(q)))
        assert all(min(best[:k+1])==r-k//2 for k in range(H))
    print('Alternating lower examples r=1..7 passed.')
    cases=0
    for size in range(1,11):
        for width in range(1,size+1):
            for horizon in range(1,9):
                d=min(horizon-1,(size//width).bit_length()-1)
                for k in range(horizon):
                    val=min(game(size,width,horizon-1,k,q) for q in range(size))
                    assert val==(0 if k>=d else horizon-1-k)
                    cases+=1
    print('Nested integer interval minimax checks:',cases)
