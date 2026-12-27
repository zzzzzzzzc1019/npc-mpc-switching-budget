"""Re-evaluate P04 (all 6001 points) and audit the published indicator table.
No MATLAB or simulation data are required. Run from this directory or elsewhere.
A shard is selected by two optional integer arguments: start and stride.
"""
from pathlib import Path
import csv, gzip, sys, time
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'note13'))
from tables import root
from physical import trace, F
if not __debug__:
    raise RuntimeError('Assertions are required')
def main(start=0,stride=1):
    assert 0<=start<stride
    stamp=time.monotonic()
    with gzip.open(root/'p04.csv.gz','rt') as f:
        rows=list(csv.reader(f))[1:]
    assert len(rows)==6001
    n=0
    for i in range(start,len(rows),stride):
        v,q,e,r,k,bad,m,d,a,b=rows[i]
        assert (int(v),int(q),int(e))==(90,7054,7000+i)
        trial=trace(F(9,10),F(int(e),100),7054,7800)
        assert trial[:7]==(int(r),int(k),bad,int(m),int(d),int(a) if a else '',int(b) if b else ''),(i,trial,rows[i])
        n+=1
        if n%200==0:print('checkpoint',i,n,round(time.monotonic()-stamp,2),flush=True)
    print('complete',n,start,stride,round(time.monotonic()-stamp,2),flush=True)
if __name__=='__main__':
    main(*map(int,sys.argv[1:]))
