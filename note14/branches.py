"""Check coverage and dominance summaries for S23/C07 and the switch row.
The full per-competitor scores except at k=1910 are not distributed.
"""
from fractions import Fraction as F
from pathlib import Path
import gzip,csv,itertools
from last import A,load
from loss import maximum
p=Path(__file__).resolve().parent
def check():
    old,_=load()
    with gzip.open(p/'branches.csv.gz','rt',encoding='ascii') as f:
        reader=csv.reader(f)
        assert next(reader)=='branch k t m qMin qMax gapLo12 vRadiusLo12'.split()
        rows=[tuple(map(int,r)) for r in reader]
    assert sorted((r[0],r[1]) for r in rows)==[(0,k) for k in range(2777)]+[(1,k) for k in range(1910,4000)]
    for b,k,t,m,lo,hi,g,v in rows:
        assert g>0 and v>10**7
        if not b:
            assert (t,m)==tuple(old[k][1:3])
            assert (lo,hi)==(6801,6821 if k==1910 else 6822)
        else:
            assert (lo,hi)==(6822 if k==1910 else (6810 if k==3602 else 6801),6822)
    L=[tuple(r[1:3]) for r in old]
    R=L[:1910]+[(t,m) for b,k,t,m,*_ in rows if b]
    assert L[1910]==(2,1) and R[1910]==(1,0)
    assert len(R)==4000 and sum(a!=b for (a,_),(b,_) in zip(L,R))==35
    for seq,total,M in [(L,3531,1778),(R,3535,1776)]:
        for (j,_),(i,m) in zip(seq,seq[1:]):
            u=[abs(s-t) for s,t in zip(A[i],A[j])]
            assert max(u)<=1 and sum(u)==m
        ms=[m for j,m in seq]
        assert sum(ms)==total and maximum(ms)==M
    assert maximum([m for j,m in L[:2776]])==1777
    assert maximum([m for j,m in L[:2777]])==1778
    bad=[k for k in range(2001) if sum(m for j,m in L[k:k+2000])>1777]
    assert len(bad)==8 and bad[0]==777 and all(sum(m for j,m in R[k:k+2000])==1776 for k in bad)
    with (p/'decide.csv').open() as f:
        r={j:(m,x,y,u,v) for j,m,x,y,u,v in (map(int,l) for l in list(csv.reader(f))[1:])}
    assert set(r)=={j for j in range(27) if max(abs(x-y) for x,y in zip(A[j],A[L[1909][0]]))<=1}
    def score(j,v,q):
        m,x,y,u,w=r[j]
        return tuple(600*(a+v*b)/10**12+q*m for a,b in [(x,u),(y,w)])
    for v in (F(79999,100000),F(80001,100000)):
        for q,winner in ((6801,2),(6821,2),(6822,1)):
            assert all(score(winner,v,q)[1]<score(j,v,q)[0] for j in r if j!=winner)
    v=F(4,5)
    a=score(1,v,0);b=score(2,v,0)
    print('k=1910 tie price',float(a[0]-b[1]),float(a[1]-b[0]))
    print('branch lengths',2777,2090,'smallest certified v radius (rounded down)',min(r[-1] for r in rows)/1e12)
    print('windows',bad,'branch checks PASS')
def state20():
    from variable import rows,opts
    z=next(z for z in rows('original') if z[:2]==['S01',2108])
    assert z[2:4]==[45,10]
    r={j:(m,x,y) for (j,m),x,y in zip(opts[10],z[4::2],z[5::2])}
    assert [r[j][0] for j in (10,20,23)]==[0,2,3]
    for ix in (1,2):assert 3*r[20][ix]>r[10][ix]+2*r[23][ix]+3
    f={j:600*x+270*y for j,(m,x,y) in r.items()}
    assert sorted(f,key=f.get)[:3]==[23,20,10]
    assert f[23]+870<f[20] and f[20]+870<f[23]+6600*10**12<f[10]-870
    assert all(f[10]+870<f[j]+4888*10**12*r[j][0] for j in f if j!=10)
    with gzip.open(p/'original.csv.gz','rt') as fp:
        m=[int(row[3]) for row in csv.reader(fp) if row[0]=='S01']
    assert len(m)==4000 and m[2108]==0 and sum(m[109:2108])==1775
    assert maximum(m[:2108])<=1777 and maximum(m)==1806
    print('S01 k2108, loss ratio lower',(f[10]-f[23]-870)/(f[20]-f[23]+870))
if __name__=='__main__':check();state20()
