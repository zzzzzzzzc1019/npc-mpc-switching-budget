"""Earliest forced switch. For each plant compute exactly the max of its plausible departures,
then the minimum of three envelopes. Keep even a single isolated admissible endpoint.
Conservative for the entire horizon, sharp only for the first-change condition."""
from fractions import Fraction as F
import json,sys
from pathlib import Path
from itertools import combinations
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'m2_datafree_r1'))
import cold as c
if not __debug__:raise RuntimeError()
s=22
def first(plant):
    x=c.start(0);out=[]
    for k in range(50):
        tab=c.predict(x,s,k)
        for j,(I,Z,M) in tab.items():
            if j!=s:
                out.append((F(6*(tab[s][0]-I),10000*M),F(6*(tab[s][1]-Z),10000*M),plant,k,j))
        y=c.run_step(x,s,k,plant)
        _,d,t=c.run_step(y,s,k+1,plant)
        if abs(d)>8*t:
            print('Plant, failing state, d',plant,k+2,float(F(d,t)))
            return out
        x=y
    raise RuntimeError()
rows=[first(p) for p in (7,10,13)]
assert max(a for a,b,*_ in rows[-1])<=F('0.017902023') and max(b for a,b,*_ in rows[-1])<=F('0.020301225')
def evalat(g,v):return g[0]+v*g[1]
def search(v):
    opt=[max(r,key=lambda a:evalat(a,v)) for r in rows]
    low=min(opt,key=lambda a:evalat(a,v))
    closed=all(any(j<s and a+b*v==evalat(low,v) for a,b,_,_,j in grp)
               for x,grp in zip(opt,rows) if evalat(x,v)==evalat(low,v))
    return low,closed
def interior(rows):
    parts={F(0),F(80)}
    for (a,b,*_),(x,y,*_) in combinations(rows,2):
        if b!=y:
            v=(x-a)/(b-y)
            if 0<v<80:parts.add(v)
    return sorted(parts)
points=interior([g for r in rows for g in r])
segments=[]
for l,h in zip(points,points[1:]):
    g,x=search((l+h)/2)
    if segments and segments[-1][2:]==[g,x] and search(l)[1]==x:segments[-1][1]=h
    else:segments.append([l,h,g,x])
out=[]
for l,h,g,x in segments:
    assert all(evalat(g,v)==evalat(search(v)[0],v) for v in (l,h))
    print(round(float(l),8),round(float(h),8),float(g[0]),float(g[1]),g[2:],x)
    out.append(dict(v_bounds=[str(l),str(h)],cap=[str(g[0]),str(g[1])],plant10=g[2],k=g[3],a=g[4],
        closed_on_open_interval=x,at_left=search(l)[1],at_right=search(h)[1]))
(root/'firstmove.json').write_text(json.dumps(out,indent=1))
