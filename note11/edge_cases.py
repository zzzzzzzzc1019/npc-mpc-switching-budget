"""Small exact rational checks, including endpoints that the three logs don't cover."""
from itertools import permutations,product
from fractions import Fraction as F
from functools import lru_cache
if not __debug__: raise RuntimeError()
def cuts(f,p):
    # Real boundary plus 'strict' bit. 'None' means an empty group.
    def cross(a,b):
        return F(6*(f[a]-f[b]),b-a),int(p[a]>p[b])
    return [max((0,0),min((max((cross(a,b) for b in range(r+1,4)
                      if f[b] is not None),default=(0,0))
                      for a in range(r+1) if f[a] is not None),default=(float('inf'),0)))
            for r in range(3)]
def direct(f,p,w):
    return min((6*a+m*w,p[m],m) for m,a in enumerate(f) if a is not None)[2]
def lattice(c):
    x,strict=c
    if x==float('inf'):return 100
    return x//1+1 if strict else -(-x//1)
@lru_cache(None)
def points(f):
    e={F(0)}
    for a in range(4):
        for b in range(a+1,4):
            if f[a] is not None and f[b] is not None:
                e.add(max(F(0),F(6*(f[a]-f[b]),b-a)))
    z=sorted(e)
    return list(e)+[(x+y)/2 for x,y in zip(z,z[1:])]+[max(z)+1]
def one():
    n=0;tests=0;families=set()
    for f in product([None,0,1,2,3],repeat=4):
        if all(x is None for x in f):continue
        for p in permutations(range(4)):
            c=cuts(f,p)
            assert c[0]>=c[1]>=c[2]
            for w in points(f):
                assert direct(f,p,w)==sum((w,0)<x for x in c)
                tests+=1
            seq=tuple(direct(f,p,w) for w in range(20))
            assert all(m==sum(lattice(x)>w for x in c) for w,m in enumerate(seq))
            families.add((seq,tuple(map(lattice,c))))
            n+=1
    print('one-row instances',n,'real tests',tests,'distinct grid patterns',len(families))
    return sorted(families)
def multi(families):
    # Deterministic traversal, three rows, two overlapping windows.
    count=0
    for i,a in enumerate(families):
        for j,b in enumerate(families):
            c=families[(37*i+13*j+2)%len(families)]
            P=[y+max(x,z) for x,y,z in zip(a[0],b[0],c[0])]
            for budget in range(7):
                cutoff=max(sorted(x[1]+b[1])[5-budget] for x in (a,c)) if budget<6 else 0
                actual=next((k for k,u in enumerate(P) if u<=budget),100)
                assert actual==cutoff
                count+=1
            for q in (0,1,3,7,19):
                L=max([0]+[u[y[q]] for y,u in (a,b,c) if y[q]<3])
                R=min([19]+[u[y[q]-1]-1 for y,u in (a,b,c) if y[q]>0])
                assert [k for k in range(20) if all(y[k]==y[q] for y,_ in (a,b,c))]==list(range(L,R+1))
                assert sum(L<=next((k for k,v in enumerate(P) if v<=z),100)<=R for z in range(7))==((P[L-1] if L else 7)-P[q])
    print('three-row budget tests',count)
if __name__=='__main__':multi(one())
