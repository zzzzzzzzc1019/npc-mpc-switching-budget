"""One causal intervention after a common reset, compared on all Note 11
cycle centres. The rule was developed after inspecting the data."""
from guard import CASES
from verify import *
from note6.verify import read
from collections import deque

def combo(R,s,t,u,inner):
    # Compare u (one opening) with a formal mixture of stay s and t (two).
    # No mixed action is physically applied. Require both coordinates strict.
    lo,hi=F(0),F(1,2)
    for ix in (0,1):
        a=R[s][ix][int(inner)];b=R[t][ix][int(inner)]
        c=R[u][ix][int(not inner)]
        if a==b:
            if a>=c:return None
        elif b>a:hi=min(hi,F(c-a,b-a))
        else:lo=max(lo,F(c-a,b-a))
    if lo>=hi:return None
    return (lo+hi)/2

def choose(R,t,f,w,mode):
    if R[t][2]!=2:return None
    s=next(a for a in R if R[a][2]==0)
    u=min((a for a in R if R[a][2]==1),key=lambda a:f[a][1])
    p=w*U/6
    # Inner and outer tests must agree before a classification is accepted.
    def event(inner):
        b=int(inner);c=1-b
        return (all(f[t][b]<f[a][c] for a in R if a!=t)
                and all(f[u][b]<f[a][c] for a in R if a!=u and R[a][2]==1)
                and f[u][b]<f[s][c]
                and (mode=="simple" or (2*p<f[u][c]-f[t][b] and f[s][b]-f[t][c]<3*p))
                and (mode in ("simple","gap") or combo(R,s,t,u,inner) is not None))
    if not event(False):return None
    assert event(True)
    return s,u

def run(v,w,mode):
    i,d,s,e,r,V,history,prior=read()
    x=step(i,d,s,e,V)
    e=rotate(e);r=rotate(rotate(r))
    q=deque(history);balance=sum(q)
    peak=0;D=max(prior,mag(x[1]));lower=0;ss=[];fire=None
    for k in range(30,4000):
        R=row(x,s,e,r,V)
        fs={a:score(y,v) for a,y in R.items()}
        t=min(R,key=lambda a:fs[a][1]+R[a][2]*w*U/6)
        assert strict(R,t,'W',v,w)
        pair=choose(R,t,fs,w,mode) if fire is None else None
        if pair is not None:
            stay,u=pair
            assert stay==s
            if mode not in ('simple','gap'):assert not outer([(R,u)],'W')
            lo=fs[u][1]-fs[t][0];hi=fs[s][0]-fs[t][1]
            eps=F(lo+hi,2*U)
            assert strict(R,u,'E',v,eps)
            fire=(k,t,u)
            if mode in ("tol","simple","gap"):t=u
            if mode=="hold":t=stay
        I,_,m,x=R[t];s=t
        ss.append(I);D=max(D,mag(x[1]));lower=max(lower,x[1][0],-x[1][1])
        q.append(m);balance+=m
        if len(q)==2000:
            peak=max(peak,balance)
            balance-=q.popleft()
        e=rotate(e);r=rotate(r)
    assert D<=8*S or lower>8*S
    z=total(ss[-2000:])
    print(mode,fire,peak,'D upper %.8f'%float(F(D,S)),'ok',D<=8*S and peak<=1777,
          'last',show_rms(scale(z,1,1000)),flush=True)
    return fire,peak,D,z

def evaluate(cases,ablate=False):
    counts=[0,0,0];series=[]
    for v,w,target in cases:
        print(v,w)
        modes=('simple','gap','tol') if ablate else ('plain','hold','tol')
        runset=[run(F(v),F(w),m) for m in modes]
        a,b,c=runset
        if not ablate:assert a[0]==b[0]==c[0] and (target is None or a[1]==target)
        active=tuple(z[1]<=1777 and z[2]<=8*S for z in runset)
        print('accepted', ''.join('1' if x else '0' for x in active),flush=True)
        for j in range(3):counts[j]+=int(active[j])
        series.append(runset)
    print('accepted totals',counts,flush=True)
    for j in (0,1):
        stats=[0,0,0]
        for x in series:
            a,c=x[j],x[2]
            if max(a[1],c[1])<=1777 and max(a[2],c[2])<=8*S:
                if c[3][1]<a[3][0]:stats[0]+=1
                elif c[3][0]>a[3][1]:stats[1]+=1
                else:stats[2]+=1
        print('vs',j,'paired RMSE lower, higher, unresolved',stats)
    return counts

if __name__=='__main__':
    if '--entry' in sys.argv:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note11'))
        from certify import cases
        entry=[(v,F(w,10**12),None) for v,_,pre,_ in cases for w in pre]
        assert len(entry)==20
        check=evaluate(entry,'--ablate' in sys.argv)
        assert check==([10,13,13] if '--ablate' in sys.argv else [10,12,13])
    else:
        check=evaluate(CASES,'--ablate' in sys.argv)
        assert check==([5,7,6] if '--ablate' in sys.argv else [3,5,6])
    print('PASS')
