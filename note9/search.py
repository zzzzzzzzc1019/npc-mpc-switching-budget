"""Check analytical lower bounds using a finite reduction of continuous code choice.
General solver, no list of forced rows or preselected schedules as input.
"""
from pathlib import Path
import sys,math,csv
from itertools import combinations
from functools import reduce
from operator import or_
from frontier import root,D
from grid import dp
inf=math.inf
def dictionary(l,u):
    # Use the greatest lower endpoint of all samples covered by a center.
    # Values below min(u) are dominated by the largest lower endpoint in that region.
    top=min(u)
    pts=set(l)
    if any(a>=b for a,b in zip(l,u)):return [],[]
    vals=[max(q for q in pts if q<top)]+sorted(q for q in pts if q>=top)
    missing={}
    for q in vals:
        bad=frozenset(i for i,(a,b) in enumerate(zip(l,u)) if not a<=q<b)
        missing.setdefault(bad,q)
    kept={q:k for k,q in missing.items() if not any(s<k for s in missing)}
    bad=list(kept.values());allpts=(1<<len(bad))-1
    X=[allpts]*len(l)
    for i,B in enumerate(bad):
        for k in B:X[k]^=1<<i
    return list(kept),X
def costs(X,d,J,ind):
    # No extreme-code theorem used. Enumerate every non-dominated palette through 4.
    result=[]
    unique=set(X)
    if d==0:return [inf]*4
    full=dp(X,J,ind,d)
    for cap in (2,3,4):
        ans=result[-1] if result else inf
        if cap>=d:ans=full
        if ans!=full:
            for ix in combinations(range(d),cap):
                m=sum(1<<j for j in ix)
                if not all(v&m for v in unique):continue
                strip=[sum(1<<b for b,k in enumerate(ix) if v>>k&1) for v in range(1<<d)]
                ans=min(ans,dp([strip[x] for x in X],J,ind,cap))
                if ans==full:break
        result.append(ans)
    return result+[full]
def predicted(r,J):
    if J>=119:return [inf]*4
    if r<211894305:return [5 if J<=43 else inf,5,5,5]
    if r<536571692:return [7 if J<=43 else inf,5 if J<=43 else 7 if J<=99 else inf,5,5]
    if J>=100:return [inf]*4
    return [7 if J<=43 else inf,6 if J<=43 else 7,6,6]
def test():
    rows=list(csv.DictReader((root/'scores.csv').open()))
    cnt=0;results=[]
    for r in [0,10**8,211894304,211894307,300000000,536571691,536571695,606239726]:
        for side in ['inner','outer']:
            inner=side=='inner'
            l=[int(row['Lhi' if inner else 'Llo'])+r for row in rows]
            u=[int(row['Ulo' if inner else 'Uhi'])-r for row in rows]
            alphabet,x=dictionary(l,u)
            for ind in [True,False]:
                for J in (0,43,44,99,100,118,119):
                    true=costs(x,len(alphabet),J,ind);expected=predicted(r,J)
                    assert true==expected,(true,expected,side,r,J,ind)
                    results.append([r/D,side,int(ind),J,len(alphabet),*true])
                    cnt+=4
        print('r=',r/D,'checked',cnt,flush=True)
    with (root/'cross.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('r,side,independent,J,nondominated,K2,K3,K4,Kunlimited'.split(','));w.writerows(results)
    print('PASS',cnt)
if __name__=='__main__':test()
