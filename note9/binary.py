"""Two-label theorem and brute-force tests on abstract ordered interval words.
The oracle chooses cuts and labels, NOT two extreme representative points.
"""
from itertools import combinations,product
from functools import reduce,lru_cache
from operator import and_
from math import inf
def two_from_endpoints(l,u):
    # continuous [l,u) or integer sets {l,...,u-1}
    if any(a>=b for a,b in zip(l,u)):return inf,-1,[]
    lo=min(u);hi=max(l)
    if hi<lo:return 0,inf,[]
    forced=[]
    for t,(a,b) in enumerate(zip(l,u)):
        high=a>=lo; low=b<=hi
        if high and low:return inf,-1,[]
        if high or low:forced.append((t,int(high)))
    cross=[(t,s) for (t,a),(s,b) in zip(forced,forced[1:]) if a!=b]
    return len(cross),min((s-t-1)//2 for t,s in cross),cross
def cuts(n,j,ind):
    for bits in range(1<<(n-1)):
        c=[t for t in range(1,n) if bits>>(t-1)&1]
        if c and (c[0]<=j or c[-1]>=n-j):continue
        if ind and any(b-a<=2*j for a,b in zip(c,c[1:])):continue
        yield c
@lru_cache(None)
def oracle_tables(n,j,ind):
    # Union of physical supports by explicit enumeration of all timing errors.
    out=[]
    for c in cuts(n,j,ind):
        A=[set() for _ in range(len(c)+1)]
        values=range(-j,j+1)
        for e in product(values,repeat=len(c) if ind else 1):
            z=[0]+[a+b for a,b in zip(c,e if ind else e*len(c))]+[n]
            for f,a,b in zip(A,z,z[1:]):
                assert b>a;f.update(range(a,b))
        out.append((c,A))
    return sorted(out,key=lambda item:len(item[0]))
def oracle(X,j,ind,cap=2,d=3):
    for c,supports in oracle_tables(len(X),j,ind):
        sub=[reduce(and_,(X[t] for t in s)) for s in supports]
        if all(sub) and any(all(q&w for w in sub) for q in range(1,1<<d) if q.bit_count()<=cap):
            return len(c)
    return inf
def test():
    cases=[(a,b) for a in range(3) for b in range(a+1,4)]
    base=tests=0
    for n in range(1,8):
        for items in product(cases,repeat=n):
            l,u=zip(*items);X=tuple((1<<b)-(1<<a) for a,b in items)
            K,J,C=two_from_endpoints(l,u)
            base+=1
            for j in range(0,(n+1)//2+1):
                for ind in [False,True]:
                    expected=K if j<=J else inf
                    assert oracle(X,j,ind)==expected,(l,u,ind,j,K,J)
                    if 0<expected<inf:
                        c=[a+1+j for a,b in C]
                        assert all(b-a>=1+2*j for a,b in zip(c,c[1:]))
                        assert all(a+1+j<=b-j for a,b in C)
                    tests+=1
        print('n<=',n,'words',base,'settings',tests,flush=True)
    print('PASS')
if __name__=='__main__':test()
