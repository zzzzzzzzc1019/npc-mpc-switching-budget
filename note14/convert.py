"""Can a single cap replicate the W=6780 policy? Minimum changes per tape.
The input uses real reduced-model W feedback. Never change actions in the replay.
"""
from race import *
v100,q=80,6780
def interval(e):
    rows=[]
    def observed(k,s,t,m,D,tol):
        best=min(s)[0];pick=next(x for x,i,j in s if i==t)
        def up(num,action):
            if num<=tol:
                # Different zero vectors coincide because sum(i)=0.
                # A nonzero class cannot be inferred from a near-zero gap.
                assert all(i==action or {i,action}<={0,13,26} for x,i,j in s if x<=best+tol),(e,k,action)
                return 0
            a=-((tol-num)//D);b=-((-tol-num)//D)
            assert a==b,(e,k,t,m,num/D,a,b)
            return a
        l=up(pick-best,t)
        h=min([3*q]+[up(x-best,i)-1 for x,i,j in s if j<m])
        assert 0<=l<=h<=3*q
        assert all(x>pick+tol for x,i,j in s if j==m and i!=t)
        rows.append((l,h,k))
    trace=run('W',v100,q,e,details=observed)
    assert not trace[5] and len(rows)==3970
    return rows,trace
def segments(r):
    count=0;l=0;h=3*q
    for a,b,k in r:
        if max(a,l)>min(b,h):
            count+=1;l,h=a,b
        else:l=max(l,a);h=min(h,b)
    return count
def dp(r):
    # fewest pieces for prefix ending at each k. Last piece can start at j
    # iff every row from j to k admits a common integer cap.
    d=[0]
    for i in range(len(r)):
        l=0;h=3*q;best=i+1
        for j in range(i,-1,-1):
            a,b,_=r[j];l=max(l,a);h=min(h,b)
            if l>h:break
            best=min(best,1+d[j])
        d.append(best)
    return d[-1]-1
def verify():
    costs=[];data=[];extra=0
    grid={r[3]:r for r in read(here/'cells20.csv.gz') if r[:3]==('W',80,q)}
    for e in gsets['62']:
        r,t=interval(e);assert grid[e]==t
        best=segments(r);assert best==dp(r)
        costs.append((best,e))
        data.append(r)
        extra+=sum(i>18000 for i,j,k in r)
        if e==1292:
            print(e,'l max, h min, K',max(r),min(r,key=lambda v:v[1]),best)
    failed=[]
    for k,states in enumerate(zip(*data),30):
        a=max((x[0],e) for x,e in zip(states,gsets['62']))
        b=min((x[1],e) for x,e in zip(states,gsets['62']))
        if a[0]>b[0]:failed.append((k,a,b))
    print('K range',min(costs),max(costs),'sum',sum(x for x,e in costs))
    print('cross-state empty',len(failed),'first',failed[:1])
    print('require >18000',extra,'sites',sum(max(r)[0]>18000 for r in data))
if __name__=='__main__':verify()
