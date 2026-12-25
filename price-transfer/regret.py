"""Exact rational brackets for minimum all-weight action regret on the
27 published F01 rows. No simulator required. Use Python 3.10+."""
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path
import csv
if not __debug__:raise RuntimeError("Assertions required")
D=10**18

def eliminate(rows):
    """Eliminate a nonnegative variable (last coefficient) from the
    maximum of affine functions. Other variables are held fixed."""
    keep={r[:-1] for r in rows if r[-1]>=0}
    for a in rows:
        if a[-1]<=0:continue
        for b in rows:
            if b[-1]>=0:continue
            keep.add(tuple((a[-1]*y-b[-1]*x)/(a[-1]-b[-1])
                           for x,y in zip(a[:-1],b[:-1])))
    return keep

def optimum(rows):
    # columns: intercept, voltage weight, scaled opening price
    stage=eliminate(rows)
    (z,)=max(eliminate(stage))
    v=max([F(0)]+[(z-a)/b for a,b in stage if b<0])
    u=max([F(0)]+[(z-a-b*v)/c for a,b,c in rows if c<0])
    assert v>=0 and u>=0 and z==max(a+b*v+c*u for a,b,c in rows)
    return z/D,v,6*u/D

def compute(block,sign):
    t=block[0]['target']
    assert all(x['target']==t for x in block)
    a=next(x for x in block if x['action']==t)
    rows={(F(0),)*3}
    for x in block:
        if x==a:continue
        rows.add((F(a['Ji']-x['Ji']+sign),F(a['Jv']-x['Jv']+sign),F(a['m']-x['m'])))
    return optimum(rows)

def main():
    path=Path(__file__).resolve().parents[1]/'note11'/'unsupported.csv'
    with path.open(encoding='utf-8-sig') as fp:
        data=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(fp)]
    result={}
    for k,g in groupby(data,key=lambda x:x['k']):
        block=list(g)
        l,_,_=compute(block,-1)
        h,v,w=compute(block,1)
        assert 0<l<=h and k not in result
        result[k]=(l,h)
        print(k,'outward ticks 1e-18',int(l*D),-((-h*D)//1),
              'upper witness v,w (rounded)',float(v),float(w))
    assert len(result)==27
    low=min(result,key=lambda k:result[k][0])
    high=max(result,key=lambda k:result[k][1])
    assert all(result[low][1]<l for k,(l,h) in result.items() if k!=low)
    assert all(result[high][0]>h for k,(l,h) in result.items() if k!=high)
    print('extrema',low,high,'widest bracket',float(max(h-l for l,h in result.values())))
    print('PASS')
if __name__=='__main__':main()
