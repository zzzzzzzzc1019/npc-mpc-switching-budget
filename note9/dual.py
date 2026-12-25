"""Two-center critical radius formula. All internal thresholds are doubled radii.
Small-case oracle enumerates nominal binary strings and all permitted shifts.
"""
from collections import deque
from itertools import product
from functools import lru_cache
from math import inf
from binary import oracle_tables, oracle
from frontier import R,D
def local(x,y,J):
    # min_{|i-j|<=2J} max(x_i,y_j) using moving minima
    q=deque();b=0;best=(inf,None,None)
    for i,w in enumerate(x):
        while b<min(len(y),i+2*J+1):
            while q and y[q[-1]]>=y[b]:q.pop()
            q.append(b);b+=1
        while q[0]<i-2*J:q.popleft()
        j=q[0];best=min(best,(max(w,y[j]),i,j))
    return best
def alternation(x,y,h):
    # h+2 letters, opposite on adjacent selected indices.
    if h+2>len(x):return inf
    d=[[-inf,-inf]]+[[inf,inf] for _ in range(h+2)]
    for i,(a,b) in enumerate(zip(x,y)):
        for k in range(min(i+1,h+2),0,-1):
            d[k][0]=min(d[k][0],max(a,d[k-1][1]))
            d[k][1]=min(d[k][1],max(b,d[k-1][0]))
    return min(d[-1])
def dual(l,u,h,J):
    m=min(u);M=max(l)
    x=[b-M for b in u];y=[m-a for a in l]
    return local(x,y,J),alternation(x,y,h)
@lru_cache(None)
def direct_patterns(n,J,ind):
    out=[]
    for cuts,supp in oracle_tables(n,J,ind):
        # With two levels, after merging identical neighbors, the labels must alternate.
        A=tuple(sorted(set().union(*supp[::2])))
        B=tuple(sorted(set().union(*supp[1::2])))
        out.append((len(cuts),A,B))
    return out
def direct(l,u,J,ind):
    n=len(l)
    best=[-inf]*n
    for m,A,B in direct_patterns(n,J,ind):
        value=min(min(u[i] for i in I)-max(l[i] for i in I) for I in [A,B] if I)
        best[m]=max(best[m],value)
    for h in range(1,n):best[h]=max(best[h],best[h-1])
    return best
def brute():
    tests=0
    for n in range(1,6):
        for W in product([(i,j) for i in range(3) for j in range(i+1,4)],repeat=n):
            l,u=zip(*W)
            for J in range(n//2+1):
                for ind in [False,True]:
                    for h,value in enumerate(direct(l,u,J,ind)):
                        a,b=dual(l,u,h,J);pred=min(a[0],b)
                        # Nonpositive scores mean infeasible for all r>=0.
                        assert max(0,value)==max(0,pred),(W,J,ind,h,value,pred)
                        tests+=1
    print('dual checks',tests,flush=True)
    for n in range(1,4):
        W=[1,3,3,6,6,6,4];X=[1]
        for k in range(n):X.extend((W if k%2==0 else W[::-1])[1:])
        for ind in (False,True):
            if n<3:
                assert oracle(X,0,ind,3)==n and oracle(X,1,ind,3)==2*n
                assert oracle(X,1,ind,2)==inf
    print('7 and 13 sample counterexamples PASS')
def actual():
    for side in [1,0]:
        l=[row[side] for row in R.values()];u=[row[3-side] for row in R.values()]
        m=min(u);M=max(l)
        x=[v-M for v in u];y=[m-v for v in l]
        for J in [0,4,5,43,44]:
            a,i,j=local(x,y,J)
            print('side',side,'J',J,'B_J',a/(2*D),'rows',30+i,30+j)
        for h in [4,5,6,7]:
            b=alternation(x,y,h)
            print('side',side,'h',h,'C_h',b/(2*D))
if __name__=='__main__':actual();brute();print('PASS')
