"""A row-by-row proof cost accounting, distinct from a tuning or timing run."""
from collections import Counter
import csv,gzip
from pathlib import Path
import math
if not __debug__:raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parents[1]
def rows(p):
    with (gzip.open(p,'rt') if p.suffix=='.gz' else p.open()) as fp:
        g=csv.reader(fp);next(g)
        for x in g:yield [int(i) if i.isdigit() else i for i in x]
def summarize():
    base=list(rows(root/'note13/base.csv.gz'))
    extra=list(rows(root/'note12/sparse601.csv'))
    full=list(rows(root/'note12/winner601.csv'))
    assert (len(base),len(extra),len(full))==(38808,466,601)
    assert set(x[2] for x in full)==set(range(700,1301))
    assert all(x[0:2]==[90,7054] and x[3]<=1777 and float(x[4])<8 for x in full)
    T=max(x[6] for x in full)
    blocked=lambda x: bool(x[5]) or x[8]>T
    N=range(30,151,5)
    remain={n:set(range(4000,7801)) for n in N}
    bad=set()
    for x in base:
        n,a,e,b,k,fail=x[:6]
        if blocked(x):remain[n].difference_update(range(a,b+1))
        if fail: bad.update((n,c) for c in range(a,b+1))
    assert 7054 in remain[90]
    remain[90].remove(7054)
    nleft=sum(map(len,remain.values()))
    assert nleft==2016
    hit=[];marks=[]
    for n in N:
        todo=remain[n].copy()
        pool=[x for x in extra if x[0]==n and blocked(x)]
        while todo:
            i=min(todo)
            best=max((x for x in pool if x[1]<=i<=x[3]),key=lambda x:x[3])
            marks.append((n,i));hit.append(best)
            todo.difference_update(range(i,best[3]+1))
    assert all(sum(n==x[0] and x[1]<=i<=x[3] for n,i in marks)<=1 for x in extra if blocked(x))
    assert len(hit)==len(marks)==362
    print('G601 competitors by exclusion step (disjoint):')
    print('anchor hard failures:',len(bad))
    print('anchor dominated, no anchor hard failure:',95025-len(bad)-1-nleft)
    print('dominated or failed in extra check:',nleft)
    print('extra records needed from the fixed pool:',len(hit))
    raw=3*95025
    assert sum(x[3]-x[1]+1 for x in base)==raw
    print('Three anchors: nominal pairs, certified rows, average pairs/row',raw,len(base),raw/len(base))
    weight=lambda x:x[3]-x[1]+1
    cost=lambda x:x[4]-29
    nominal=raw*3970
    early=sum(weight(x)*cost(x) for x in base)
    interval=sum(cost(x) for x in base)
    print('Three anchors, replayed decisions; unmerged, early-stop, interval:',nominal,early,interval)
    print('Interval vs early stop ratio:',interval/early,'vs naive:',interval/nominal)
    print('Extra 362 rows, decisions:',sum(map(cost,hit)))
    print('Full winner including anchors:',601*3970)
    print('All records verified from provided data; no elapsed-time inference.')
    d={};hard=set();counts=0;best=(80,6780)
    for x in rows(root/'note14/cells20.csv.gz'):
        if x[0]!='W':continue
        key=tuple(x[1:3]);counts+=1
        d[key]=max(d.get(key,0),x[8] or 0)
        if x[5]:hard.add(key)
    assert (len(d),len(hard),counts)==(22525,20202,34431)
    assert min(x for k,x in d.items() if k not in hard and k!=best)>d[best]+1
    print('W 62 sites: rows, disqualified, lower-bound exclusion, winner:',counts,len(hard),len(d)-len(hard)-1,best)
if __name__=='__main__':summarize()
