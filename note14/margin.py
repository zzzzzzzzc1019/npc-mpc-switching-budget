"""Joint interval preserving the E3 9300 decision trace on G62.
Y is multiplied by dv and all prices are in units of 1/(6e6).
"""
from race import *
def held(e,nom=9300):
    L=R=10**70;dv=10**30;left=right=at=-1
    center=nom
    def visit(k,scored,t,m,unit,tol):
        nonlocal L,R,left,right,dv,at
        best=min(scored)[0]
        chosen=next(z for z,j,r in scored if j==t)
        l=(center*unit+best-chosen-tol)*10**12//unit
        if l<L:L=l;left=k
        for z,j,r in scored:
            if r<m:
                h=(z-best-center*unit-tol)*10**12//unit
                if h<R:R=h;right=k
            if r==m and j!=t:
                a=(z-chosen-tol)*10**12//unit
                if a<dv:dv=a;at=k
    def voltage(d,u):
        # Certify squared differences of predicted imbalance <= 20^2.
        assert abs(d)+10*u<20*D
    row=run('E',80,nom,e,details=visit,voltage=voltage)
    assert not row[5] and min(L,R,dv)>0
    return [e,L,R,dv,left,right,at,*row[6:12]]
def verify():
    t=[held(e) for e in gsets['62']]
    for j in (1,2,3):print(j,min((r[j]/1e12,r[0],r[j+3]) for r in t))
    print(max(r[7] for r in t),max(r[8] for r in t)/1e9,math.sqrt(max(r[10] for r in t)/1e12),max(r[12] for r in t)/1e9)
    with gzip.open(here/'crest.csv.gz','rt') as f:
        data={int(r['ell1000']):r for r in csv.DictReader(f) if r['mode']=='E' and int(r['code'])==9300}
    for r in t:
        assert r[7:]==[int(data[r[0]][name]) for name in header[6:12]]
        # Threshold jitter .003 codes, v jitter 1.e-8. 600 * 400 * 1.e-8 = .0024.
        assert min(r[1:3])>5400000000 and r[3]>2400000000
        assert r[7]<=1777 and r[8]<=8000000000 and r[12]<=9600*10**9
        assert r[10]<231**2*10**8
    return t
if __name__=='__main__':verify()
