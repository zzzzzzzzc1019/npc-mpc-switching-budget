"""Independent integer combinatorics. Only counts legal paths, not physical reachability."""
from itertools import product
from math import comb
from collections import defaultdict
from pathlib import Path
import csv
def counts(n):
    one=[comb(n,j)*2**((j+1)//2) for j in range(n+1)]
    h=[0]*(3*n+1)
    for i,j,k in product(range(n+1),repeat=3):
        h[i+j+k]+=one[i]*one[j]*one[k]
    return h

def val(v,i):
    return v[i] if 0<=i<len(v) else 0

def verify(max_n):
    actions=list(product([-1,0,1],repeat=3))
    graph={s:[(t,sum(a)) for t in actions if max(a:=[abs(x-y) for x,y in zip(s,t)])<=1] for s in actions}
    rows=[]
    dp={((0,0,0),0):1}
    h=[counts(0)]
    raw=defaultdict(int);below=defaultdict(int)
    for n in range(1,max_n+1):
        nxt=defaultdict(int)
        for (s,c),v in dp.items():
            for t,m in graph[s]:
                nxt[t,c+m]+=v
                for b in range(c,c+m): raw[b]+=v
            assert max(m for _,m in graph[s])==3
            for b in (c+1,c+2): below[b]+=v
        exact=counts(n)
        assert [sum(nxt.get((t,c),0) for t in actions) for c in range(3*n+1)]==exact
        for b in range(3*n):
            H=sum(exact[:b+1])
            g1=sum(val(a,b-1)+val(a,b-2) for a in h)
            g2=val(h[-1],b)
            assert g1==below[b] and g2==sum(v for (s,c),v in dp.items() if c==b)
            assert 3*g1<=exact[b]+val(exact,b-1) and g2<=exact[b]
            assert 3*(g1+g2)<=4*H
            rows.append((n,b,raw[b],g1,g2,H))
        dp=nxt
        h.append(exact)
    return rows
if __name__=='__main__':
    assert __debug__
    rows=verify(25)
    print('cases',len(rows),'N B raw below at H')
    for row in rows:
        if row[:2] in ((5,4),(11,7),(20,17),(21,18),(25,4)): print(*row)
    with Path(__file__).with_name('groups.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('N B raw below at H'.split())
        w.writerows(rows)
