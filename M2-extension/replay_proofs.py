"""Slower replay of inherited scenario rows. No MATLAB. Use Python -B.
Two runs: 'tiers' checks both supplementary grids and extra coarse witnesses.
'base' covers the three original anchors. Optional shard index and stride.
"""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note13'))
from tables import root,load
from physical import trace,F
if not __debug__:raise RuntimeError('Enable assertions')
def records(group):
    assert group in ('base','tiers')
    if group=='base':
        yield from load(root/'base.csv.gz')
        return
    checked=set()
    for key in ('6001','601','61','602M','602V','608'):
        for z in load(root/('cert'+key+'.csv.gz')):
            if key not in ('6001','601') and z[2]%10:continue
            if z not in checked:
                checked.add(z)
                yield z
def replay(group,start=0,stride=1):
    assert 0<=start<stride
    count=0;stamp=time.monotonic()
    for i,row in enumerate(records(group)):
        if i%stride!=start:continue
        n,q,e,*_=row
        z=trace(F(n,100),F(e,100),q,7800)
        assert z[:7]==row[3:],(i,z,row)
        count+=1
        if count%250==0:print('verified',group,count,round(time.monotonic()-stamp,1),flush=True)
    print('complete',group,start,stride,count,round(time.monotonic()-stamp,1),flush=True)
if __name__=='__main__':replay(sys.argv[1],*map(int,sys.argv[2:]))
