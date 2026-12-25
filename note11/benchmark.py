"""Summarise the finite reset map and its grid benchmark. Requires the three CSVs."""
from pathlib import Path
from math import sqrt
from itertools import groupby
from collections import Counter
import csv
if not __debug__:raise RuntimeError('assertions required')
ROOT=Path(__file__).resolve().parent
BASE=(0,100,300,500,800,1200,2000)
B=1777
V=8*10**9
def dataset(f):
    with (ROOT/f).open() as fd:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(fd)]
    assert [r['q'] for r in rows]==list(range(2001))
    for j,r in enumerate(rows):
        assert r['freeze_prev']>B>=r['freeze_at']
        assert r['peak_lo_nV']>V or r['peak_hi_nV']<=V
        assert 0<=r['L']<=j<=r['R']
        assert (r['M']<=B)==(r['qnext']<=r['L'])
        assert 0<=r['qnext']<=2000
        assert (r['first_diff']==-1)==(r['qnext']==r['L'])
        if r['L']<j:
            assert {k:v for k,v in r.items() if k!='q'}=={k:v for k,v in rows[j-1].items() if k!='q'}
        if r['R']>j:assert j==2000 or rows[j+1]['L']==r['L']
    return rows

def cycles(T):
    out=Counter()
    for start in range(len(T)):
        seq=[];j=start
        while j not in seq:
            seq.append(j)
            j=T[j]
        cyc=seq[seq.index(j):]
        i=cyc.index(min(cyc))
        out[tuple(cyc[i:]+cyc[:i])]+=1
    return out

def bench(s,v,f):
    rows=dataset(f);g=range(len(rows))
    M=[r['M'] for r in rows];T=[r['qnext'] for r in rows]
    d=[r['peak_hi_nV'] for r in rows]
    e=[r['mse_hi_1e12'] for r in rows]
    ok=lambda j:M[j]<=B and d[j]<=V
    def best(sub):
        feasible=sorted((e[q],q) for q in set(sub) if ok(q))
        if not feasible:return None
        q=feasible[0][1]
        for _,j in feasible[1:]:
            assert rows[j]['mse_lo_1e12']>e[q] or rows[j]['L']==rows[q]['L']
        return q
    def short(q):
        if q is None:return '-'
        return (q,M[q],d[q]/1e9,round(sqrt(e[q]/1e12),8))
    def runs(seq):
        return sum(y for y,_ in groupby(seq))
    print('v',v,'source count',len(g),'cells',sum(r['q']==r['L'] for r in rows))
    print('original B / both / B runs / both runs',sum(M[j]<=B for j in g),sum(map(ok,g)),
          runs(M[j]<=B for j in g),runs(ok(j) for j in g))
    print('smallest B / smallest both / best',short(next(j for j in g if M[j]<=B)),short(next(j for j in g if ok(j))),short(best(g)))
    print('pilot',short(s),'->',short(T[s]),'frozen',rows[s]['freeze_at'])
    print('M2: distinct / B pass / both / keep / B fail worst / joint losses / joint gains',
          len(set(T)),sum(M[t]<=B for t in T),sum(map(ok,T)),sum(r['first_diff']<0 for r in rows),
          max(M[t]-B for t in T),sum(ok(j) and not ok(T[j]) for j in g),sum(not ok(j) and ok(T[j]) for j in g))
    print('distinct T: B / both / best',sum(M[t]<=B for t in set(T)),sum(map(ok,set(T))),short(best(T)))
    pairs=[(rows[j],rows[T[j]]) for j in g if ok(j) and ok(T[j])]
    down=sum(b['mse_hi_1e12']<a['mse_lo_1e12'] for a,b in pairs)
    up=sum(a['mse_hi_1e12']<b['mse_lo_1e12'] for a,b in pairs)
    same=sum(a['L']==b['L'] for a,b in pairs)
    assert down+up+same==len(pairs)
    print('both eligible / lower RMSE / higher RMSE / same word',len(pairs),down,up,same)
    print('budget reversals',sum(M[j]<=B<M[j+1] for j in g[:-1]),'first',next(((j,M[j],M[j+1]) for j in g[:-1] if M[j]<=B<M[j+1]),None))
    print('cycles and basin size',cycles(T))
    lower=next(i for i in range(len(BASE)-1) if M[BASE[i]]>B>=M[BASE[i+1]])
    a,b=BASE[lower:lower+2]
    bis=[]
    for _ in BASE:
        mid=(a+b)//2
        assert a<mid<b
        bis.append(mid)
        if M[mid]>B:a=mid
        else:b=mid
    add=[T[j] for j in BASE]
    print('base',short(best(BASE)))
    for name,extra in [('M2',add),('bisect',bis)]:
        pool=set(BASE).union(extra)
        print(name,extra,'#unique',len(pool),'#both new',sum(map(ok,pool.difference(BASE))),'winner',short(best(pool)))
    print('best details',rows[best(g)])
    print('-----------')
if __name__=='__main__':
    for args in [(500,'0.4','loop.csv'),(600,'0.8','loop08.csv'),(800,'1.5','loop15.csv')]:
        bench(*args)
