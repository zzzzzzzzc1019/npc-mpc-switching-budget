"""Prefix search, finite constant-price grid. python -B sweep12.py"""
from pathlib import Path
import csv,sys,time,os
from fractions import Fraction as F
from math import sqrt
root=Path(__file__).resolve().parent
note11=root.parent/'note11'
sys.path.insert(0,str(note11))
from prefix12 import leaves,D
from benchmark import dataset
if not __debug__: raise RuntimeError('enable assertions')
archive={40:'loop.csv',80:'loop08.csv',150:'loop15.csv'}
def run(n,left,right):
    target=root/f'v{n}_{left}_{right}.csv'
    if target.exists():return
    v=F(n,100); print('start',time.ctime(),v,left,right,flush=True)
    rows=dataset(archive[n]) if n in archive else None
    pos=left; best=[];count=0
    with target.with_suffix('.part').open('w',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('left right k fail M_sofar peakHi_nV mseLo_e12 mseHi_e12 split'.split())
        split={left:29}
        result=sorted(leaves(v,right,1000000,left,split))
        assert set(split)=={row[0] for row in result}
        for l,r,k,fail,m,p,ss,err in result:
            assert l==pos<=r<=right
            pos=r+1
            unit=6000*D**2//10**12
            a=(ss-err)//unit;b=-(-(ss+err)//unit)
            ph=-(-(p*10**9)//D)
            if not fail:
                assert k==3999 and m<=1777 and ph<=8000000000
                best.append((b,l,r,a,m,ph));count+=r-l+1
            if rows:
                for j in range((l+9)//10,r//10+1):
                    y=rows[j]
                    assert (y['M']<=1777 and y['peak_hi_nV']<=8*10**9)==(not fail)
                    if not fail:assert (a,b,m,ph)==tuple(y[key] for key in ('mse_lo_1e12','mse_hi_1e12','M','peak_hi_nV'))
                    if 'V' in fail:assert y['peak_lo_nV']>8*10**9
                    if 'M' in fail:assert y['M']>1777
            w.writerow((l,r,k,fail,m,ph,a if not fail else '',b if not fail else '',split[l]))
    assert pos==right+1
    if best:
        g=min(best)
        assert all(y[3]>g[0] for y in best if y!=g)
        print('PASS',n,left,right,count,g,sqrt(g[0]/1e12),flush=True)
    else:print('NONE',n,left,right,flush=True)
    target.with_suffix('.part').rename(target)
if __name__=='__main__':
    if len(sys.argv)>1:
        run(*map(int,sys.argv[1:]))
    else:
        for n in (80,40,150):run(n,4000,7800)
        for n in (40,80,150):
            run(n,0,3999);run(n,7801,20000)
        for n in (75,85,70,90,35,45,30,50,55,60,65,95,100,105,110,115,120,125,130,135,140,145):
            run(n,4000,7800)
