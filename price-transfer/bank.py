"""Forward W control and certified epsilon replay with the same fixed v.
Python 3.10+, no dependencies beyond verify.py and ../note6/verify.py.
"""
from verify import *
from collections import Counter

def count_changes(seq):
    # A feasible constant segment can be extended greedily until empty.
    L=0
    H=None
    K=0
    for l,h in seq:
        assert h is None or l<h
        a=max(L,l)
        b=h if H is None else H if h is None else min(h,H)
        if b is not None and a>=b:
            K+=1;L=l;H=h
        else: L=a;H=b
    return K

def breaks(masks):
    k=0;choices=7
    for m in masks:
        assert m
        if not m&choices:k+=1;choices=m
        else:choices&=m
    return k

def greedy(masks):
    code=0;cuts=-1
    for m in masks:
        if not code&m:
            cuts+=1;code=m&-m
    return cuts

def run(v,w,amp,n=4000):
    V=enclose(18000)
    e=[enclose(a) for a in (0,-7071,7071)]
    r=[enclose(a) for a in (0,-amp,amp)]
    s=A.index((0,-1,1));x=step(r,enclose(0),s,e,V)
    e=rotate(e);r=rotate(rotate(r))
    ms=[];ss=[];D=mag(x[1])
    path=[]
    inner=[];outermost=[];masks=[];price=w*U/6
    for j in range(n):
        R=row(x,s,e,r,V)
        f={a:score(y,v) for a,y in R.items()}
        t=min(f,key=lambda a:f[a][1]+R[a][2]*price)
        assert strict(R,t,'W',v,w),('indeterminate',j,t)
        path.append((R,t))
        I,_,m,x=R[t];s=t
        b0=min(q[0] for q in f.values());b1=min(q[1] for q in f.values())
        low=[f[a] for a in R if R[a][2]<m]
        l=max(0,f[t][0]-b1);L=f[t][1]-b0
        h=min(q[0] for q in low)-b1 if low else None
        H=min(q[1] for q in low)-b0 if low else None
        inner.append((L,h));outermost.append((l,H))
        def mask(a,b):
            return sum(1<<(z-1) for z in (1,2,3)
                       if a<=z*price and (b is None or z*price<b))
        yes=mask(L,h)
        assert yes==mask(l,H) and yes
        masks.append(yes)
        D=max(D,mag(x[1]));ms.append(m);ss.append(I)
        e=rotate(e);r=rotate(r)
    P=[0]
    for a in ms:P.append(P[-1]+a)
    peak=max(b-a for a,b in zip(P,P[2000:]))
    print('v w amp n peak dmax rms',v,w,amp,n,peak,float(F(D,S)),show_rms(scale(total(ss),2,n)))
    disjoint=[]
    for j,(l,h) in sorted(enumerate(outermost),key=lambda z:(z[1][1] is None,z[1][1])):
        if not disjoint or (disjoint[-1][2] is not None and l>=disjoint[-1][2]):
            disjoint.append((j,l,h))
    print('disjoint',[(j,l/U,h/U if h is not None else None) for j,l,h in disjoint])
    print('K',count_changes(outermost),count_changes(inner),breaks(masks),greedy(masks),'masks',sorted(Counter(masks).items()))
    return inner,outermost,masks,disjoint,peak,D,path


# A finite collection of disallowed intervals in v prevents a shared E pair.
def necessary(path):
    lines=[];low=[(0,0)];high=[]
    for R,t in path:
        I,D,m,_=R[t]
        # Use interval relaxation. No endpoint based on nearest rounding.
        for a,(J,H,n,_) in R.items():
            if a==t:continue
            p,q=J[1]-I[0],H[1]-D[0]
            if n<=m:lines.append((p,q))
            low.append((-p,-q))
            if n<m:high.append((R,J[1],H[1]))
    dom=intersect(lines)
    if dom is None:return None
    left,right=dom
    # Check successive boundary points from the right using lexicographic
    # (value,slope) comparisons. All forbidden intervals are closed.
    while True:
        u,z=left.numerator,left.denominator
        a,b=max(low,key=lambda y:(y[0]*z+y[1]*u,y[1]))
        best=left
        cache={}
        for R,d,e in high:
            key=id(R)
            if key not in cache:
                cache[key]=min((I[0]*z+D[0]*u,D[0]) for I,D,_,_ in R.values())
            value,slope=cache[key]
            if ((d-a)*z+(e-b)*u,e-b)>(value,slope):continue
            gap=intersect((a+I[0]-d,b+D[0]-e) for I,D,_,_ in R.values())
            assert gap is not None and gap[0]<=left
            stop=gap[1]
            if stop is None or (right is not None and stop>=right):return None
            best=max(best,stop)
        if best==left:return left,right
        left=best

def fit(path,v):
    # Return one strictly feasible common epsilon or None.
    lm=0;hm=None
    for R,t in path:
        f={a:score(y,v) for a,y in R.items()}
        m=R[t][2]
        b=min(c[0] for c in f.values());B=min(c[1] for c in f.values())
        lm=max(lm,f[t][1]-b)
        for a,y in R.items():
            if a==t:continue
            if y[2]==m and f[t][1]>=f[a][0]:return None
            if y[2]<m:
                diff=f[a][0]-B
                if hm is None or hm>diff:hm=diff
        if hm is not None and lm>=hm:return None
    return F(lm+hm,2*U) if hm is not None else F(lm+1,U)

def prove_segment(path,base,domain):
    v,h=domain
    for t in [base,v,v+F('1e-12'),v+F('1e-22'),v+F('1e-30')]:
        if h is not None and t>h:continue
        p=fit(path,t)
        if p is not None:
            assert all(strict(R,a,'E',t,p) for R,a in path)
            return t,p
    raise AssertionError(('no witness',len(path),domain))

def flex(path,base):
    start=0;part=[]
    for end in range(1,len(path)+1):
        new=necessary(path[start:end])
        if new is None:
            part.append((start,end-1,*prove_segment(path[start:end-1],base,dom)))
            start=end-1
            new=necessary(path[start:end]);assert new is not None
        dom=new
    part.append((start,len(path),*prove_segment(path[start:],base,dom)))
    print('min changes both v,eps',len(part)-1,'segments',len(part))
    return part

def verify_pair(u,z):
    """Independent exclusion. Enumerate both minimizing actions, use
    rational inequalities only, allow even epsilon boundary ties."""
    from itertools import product
    (R,t),(Q,s)=u,z
    cases=0
    for j,k in product(R,Q):
        # Each pair of possible reference minima gets a separate convex set.
        lines=[];lower=[(0,0)];upper=[]
        for T,b,a in [(R,j,t),(Q,k,s)]:
            I,D,m,_=T[a];Y,Z,n,_=T[b]
            lower.append((I[0]-Y[1],D[0]-Z[1]))
            for J,H,l,_ in T.values():
                lines.append((J[1]-Y[0],H[1]-Z[0]))
                if l==m:lines.append((J[1]-I[0],H[1]-D[0]))
                if l<m:upper.append((J[1]-Y[0],H[1]-Z[0]))
        lines.extend((c-a,d-b) for a,b in lower for c,d in upper)
        lo=max([F(0)]+[F(-a,b) for a,b in lines if b>0])
        assert any(a+b*lo<0 for a,b in lines if b<=0), (j,k)
        cases+=1
    return cases

def check_frozen():
    import csv
    D=10**18
    path=Path(__file__).resolve().parents[1]/'note11'/'frozen.csv'
    with path.open(encoding='utf-8-sig') as f:
        data=list(csv.DictReader(f))
    for case,w,expected in [(1,'.005',(367,505,505)),(2,'.006',(396,547,551)),
                             (3,'.008',(464,643,658))]:
        price=F(w)*D/6
        inner=[];outside=[];masks=[]
        for r in data:
            if int(r['id'])!=case:continue
            assert int(r['k'])==len(masks)
            costs=[int(r[f'F{m}']) for m in range(4)]
            t=min(range(4),key=lambda m:costs[m]+m*price)
            assert all(costs[t]+1+t*price < costs[j]+j*price for j in range(4) if j!=t)
            assert int(r[f'ID{t}'])==int(r['cmd'])>=0
            l=costs[t]-min(costs)
            h=min(costs[:t])-min(costs) if t else None
            a,b=l+1,None if h is None else h-1
            c,d=max(0,l-1),None if h is None else h+1
            inner.append((a,b));outside.append((c,d))
            def mask(x,y):
                return sum(1<<(k-1) for k in range(1,4)
                           if x<=k*price and (y is None or k*price<y))
            yes=mask(a,b)
            assert yes==mask(c,d) and yes
            masks.append(yes)
        assert len(masks)==4000
        k=count_changes(inner)
        assert k==count_changes(outside)
        ans=k,breaks(masks),greedy(masks)
        assert ans==expected
        print('frozen W0'+str(case),'free eps, fixed bank, causal',ans)

if __name__=='__main__':
    check_frozen()
    for v,w,expected in [('.4','.005',(1743,252,337,483,484)),
                         ('.8','.006',(1703,285,405,580,589)),
                         ('1.5','.008',(1658,327,486,648,667))]:
        inn,outside,masks,disjoint,M,D,path=run(F(v),F(w),F('70.03'))
        assert M<=1777 and D<=8*S
        parts=flex(path,F(v))
        n=count_changes(inn)
        assert n==count_changes(outside)
        assert (M,len(parts)-1,n,breaks(masks),greedy(masks))==expected
        if v=='1.5':
            count=0
            for i,j in [(2,888),(2,1199),(888,1199)]:
                pair=[path[i],path[j]]
                assert necessary(pair) is None and not outer(pair,'E')
                count+=verify_pair(*pair)
            assert count==576 and len(disjoint)==3
            print('all three pairs disjoint, checked',count,'reference pairs')
    print('PASS')
