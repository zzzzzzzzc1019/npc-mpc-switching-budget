"""Optional NumPy audit of every nonempty request sequence in the stated boxes."""
from itertools import product
import numpy as np
if not __debug__: raise RuntimeError
INF=3000
def all_words(X,d,J,ind):
    # Costs by code and cooldown. No lists of segments or cuts.
    n,b=X.shape
    gap=2*J+1 if ind else 1
    cost=np.full((gap,d,b),INF,dtype=np.int16)
    for i in range(n):
        ok=np.bitwise_and.reduce(X[max(i-J,0):i+J+1],axis=0)
        if not i:
            cost[0]=0
        elif J<i<n-J:
            update=cost[0].min(axis=0)+1
            if gap>1:
                cost[0]=np.minimum(cost[0],cost[1])
                cost[1:-1]=cost[2:].copy()
                cost[-1]=update
            else:
                np.minimum(cost[0],update,out=cost[0])
        # During both endpoint guard bands no new switch is possible.
        for a in range(d):
            cost[:,a,:][:,ok&(1<<a)==0]=INF
        np.minimum(cost,INF,out=cost)
    return cost.min(axis=(0,1))
def nominal(X,d,cap):
    # Encode lexicographic pair (#cuts, surcharge) by radix 64 in these small boxes.
    n,b=X.shape
    cost=np.zeros((d,b),dtype=np.int16)
    for i in range(n):
        if i:
            left=cost.copy()
            for a,b1 in product(range(d),repeat=2):
                if a==b1:continue
                c=sum(((X[i-1]&X[i])>>z)&1 for z in range(d) if z not in (a,b1))
                cost[b1]=np.minimum(cost[b1],left[a]+64+np.minimum(c,cap))
        for a in range(d):
            cost[a,X[i]&(1<<a)==0]=INF
    return divmod(cost.min(axis=0),64)
def check(d,n,J):
    count=((1<<d)-1)**n
    total=np.zeros((2,3),dtype=np.int64)
    for start in range(0,count,32768):
        x=np.arange(start,min(start+32768,count))
        X=np.array([1+(x//((1<<d)-1)**i)%((1<<d)-1) for i in range(n)],dtype=np.int16)
        k=all_words(X,d,0,False)
        prev=k
        for r,ind in enumerate((False,True)):
            cap=2 if ind else 2*J
            k0,c=nominal(X,d,cap)
            v=all_words(X,d,J,ind)
            assert np.all(k==k0) and np.all(prev<=v)
            prev=v
            feasible=(v<INF)&(k>0)
            W=k+c
            U=k*min(d-1,cap+1)
            assert np.all((v<=W)|(v==INF)) and np.all(W<=U)
            total[r]+=[feasible.sum(), (feasible&(W<U)).sum(), (feasible&(W<U)&(W==v)).sum()]
    print((d,n,J),count,total.tolist())
print('d,n,J / tested / common then independent: finite positive, strict improvement, strict and tight')
for box in [(2,9,1),(3,7,1),(4,5,1),(3,7,2),(4,6,1)]:
    check(*box)
print('PASS')
