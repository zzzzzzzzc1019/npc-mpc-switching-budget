from collections import deque
from math import inf
def lower(X,J,d=8):
    # For [a,b) legal including shifted edges, earliest permitted a.
    last=[-1]*d;right=0;L=[0]
    for b in range(1,len(X)+1):
        while right<min(len(X),b+J):
            bad=((1<<d)-1)^X[right]
            while bad:
                q=bad & -bad
                last[q.bit_length()-1]=right
                bad-=q
            right+=1
        k=min(last)
        L.append(0 if k<0 else k+J+1)
    return L
def dp(X,J,ind,d=8):
    n=len(X);gap=1+2*J*ind;cost=[0]+[inf]*n
    L=lower(X,J,d)
    q=deque();nexta=1+J
    for b in range(1,n+1):
        if b<n and not (1+J<=b<=n-J-1):continue
        right=min(n-J-1,b-gap) if b<n else n-J-1
        while nexta<=right:
            if cost[nexta]<inf:
                while q and cost[q[-1]]>=cost[nexta]:q.pop()
                q.append(nexta)
            nexta+=1
        while q and q[0]<L[b]:q.popleft()
        if not L[b]:cost[b]=1
        elif q:cost[b]=cost[q[0]]+1
    return cost[n]-1
