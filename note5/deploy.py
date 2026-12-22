"""Read-only offline export. No certified lookup if ANY requested ell is uncovered."""
from pathbox import *
from decimal import Decimal,getcontext
getcontext().prec=42
def dec(f):
    return str(Decimal(f.numerator)/Decimal(f.denominator))
def read():
    with (here/'pathbox.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert [int(r['j']) for r in rows]==list(range(70,131))
    return rows
def select(rows,domains,bits=24,fx=Q('1e-8'),eta=Q('1e-8')):
    # fx bounds scalar applied epsilon error. eta bounds EACH score. Eligibility must agree.
    assert fx>=0 and eta>=0 and bits>=0 and domains
    use=set()
    for lo,hi in domains:
        assert lo<=hi
        z=lo
        for i,r in enumerate(rows):
            a0,b0=Q(r['lo']),Q(r['hi'])
            if b0<z:continue
            if a0>z:return None
            use.add(i)
            if b0>=hi:break
            z=b0
        else:return None
    rs=[rows[i] for i in use]
    if any(int(r['M'])>1777 or Q(int(r['gap']),S)<=2*eta for r in rs):return None
    L=max(Q(int(r['L']),S) for r in rs)
    U=min(Q(int(r['U']),S) for r in rs)
    d=fx+2*eta
    scale=1<<bits
    # Strict lower and upper for positive margin
    first=int((L+d)*scale//1)+1
    last=-int((-(U-d)*scale)//1)-1
    if last<first:return None
    q=max(first,min(last,round((L+U)*scale/2)))
    x=Q(q,scale)
    return q,x,L,U,min(x-L,U-x)-d,first,last
def rerun(t):
    j,l,r,x,rad=t
    v=a.proof(x,[(l,r)]*2000,rad)
    assert v is not None
    return (j,sum(v[1]),sum(v[1][:-1]))
if __name__=='__main__':
    assert __debug__
    rs=read()
    allboxes=[(Q(r['lo']),Q(r['hi'])) for r in rs]
    ans=select(rs,allboxes)
    assert ans
    print('all 61 boxes: q24,x,L,U,extra slack,first,last',*[dec(v) for v in ans],flush=True)
    print('accepted fractional bit counts',[i for i in range(1,29) if select(rs,allboxes,i)])
    print('nominal box only',*[dec(v) for v in select(rs,[allboxes[30]])])
    left=Q('.7');right=Q('1.3')
    assert select(rs,[(left,right)]) is None
    assert select(rs,[(Q('.99999'),Q('1.00001'))]) is None
    assert select(rs,[(Q(1),Q(1))])
    assert select(rs,allboxes,eta=Q('1e-6')) is None
    print('whole domain, gap, excess error: REJECT')
    with ProcessPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(rerun,[(int(r['j']),*lr,ans[1],Q('3e-8')) for lr,r in zip(allboxes,rs)]))
    assert results==[(int(r['j']),int(r['M']),int(r['Q'])) for r in rs]
    print('second implementation: all 61 replayed with +/- 3e-8 nominal scores; M range',min(r[1] for r in results),max(r[1] for r in results))
