"""Optional: check the public three-symbol trace against a local D interval file."""
from itertools import groupby
from pathlib import Path
import sys,csv
if not __debug__:raise RuntimeError
with Path(sys.argv[1]).open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert [int(r['k']) for r in rows]==list(range(30,4000))
def mask(r,lower,upper):
    return sum(1<<i for i,p in enumerate([51228,50871,51052])
               if all(50859<=v<=51348 and int(r[lower])<=v*50000*2**135<int(r[upper])
                      for v in range(p-12,p+13)))
X=[mask(r,'innerL','innerU') for r in rows]
assert X==[mask(r,'lo','hi') for r in rows] and min(X)>0
s='first,last,mask\n'
i=30
for x,g in groupby(X):
    n=len(list(g))
    s+=f'{i},{i+n-1},{x}\n'
    i+=n
assert i==4000
out=Path(__file__).with_name('D3.csv')
if out.exists(): assert out.read_text()==s
else: out.write_text(s,encoding='ascii',newline='\n')
print('D3.csv verified, rows',len(s.splitlines())-1)
