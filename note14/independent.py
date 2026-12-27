"""Numerical cross-check of all positive repair witnesses with a second solver.
No contest.py, orbit.py, or state tables. Shares only seed.json and the report.
Round to nearest with ties up at 60 decimals. This is a reproducibility check,
not a stand-alone proof of enclosures. Use verifyrepair and bridge for certificates.
"""
import sys,os,gzip,csv,json,ctypes,time
from pathlib import Path
from itertools import product
from decimal import Decimal as R, getcontext
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
if not __debug__:raise RuntimeError('Assertions required')
if os.name=='nt':ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
here=Path(__file__).resolve().parent
getcontext().prec=82
A=10**60;A2=A*A
seed=json.loads((here.parent/'note6'/'seed.json').read_text())
def part(q):return R.from_float(float.fromhex(q))
def centered(k):
    a=list(map(part,seed[k]));b=sum(a)/3
    return tuple(round((t-b)*A) for t in a)
x0=centered('iabc')
h0=round((part(seed['upper'])-part(seed['lower']))*A)
bus=round((part(seed['upper'])+part(seed['lower']))*A)
theta=R('3.1415926535897932384626433832795028841971693993751058209749445923078164062862')/1000
c,s=R(1),theta
t=theta
for j in range(2,64):
    t*=theta/j
    if j%2==0:c+=(-1)**(j//2)*t
    if j%2:s+=(-1)**(j//2)*t
c=round(c*A);s=round(s/R(3).sqrt()*A)
def rotate(q):return tuple((p*c+s*(q[i-1]-q[(i+1)%3])+A//2)//A for i,p in enumerate(q))
@lru_cache(None)
def frame():
    e=centered('D2_eabc');r=centered('iref')
    seq=[]
    for k in range(30,4000):
        after=rotate(e);r=rotate(r)
        seq.append((k,e,after,rotate(r)));e=after
    return seq
acts=list(product((-1,0,1),repeat=3))
# Denominator 41340 combines projection by 3, split by 2, and L/Ts.
# 30*p_projected = sum of two precomputed pole terms.
table=[]
for a in acts:
    z=sum(a);b=sum(map(abs,a))
    table.append((*[5*bus*(3*t-z) for t in a],*[5*(3*abs(t)-b) for t in a],
                  *[int(t==0) for t in a]))
moves=[[(sum(abs(a-b) for a,b in zip(old,j)),table[i],i) for i,j in enumerate(acts)
        if max(abs(a-b) for a,b in zip(old,j))<=1] for old in acts]
def advance(x,y,z,d,I,e,Q):
    a,b,c,p,q,r,i,j,k=table[I]
    y1=x+((30*e[0]-3*x-a-p*d)*10**6+Q//2)//Q
    y2=y+((30*e[1]-3*y-b-q*d)*10**6+Q//2)//Q
    y3=z+((30*e[2]-3*z-c-r*d)*10**6+Q//2)//Q
    return y1,y2,y3,d+(22-i*x-j*y-k*z)//44
def check(args):
    t,ell,M,Dhi,low,up,gl,gh=args
    X=(*x0,h0);I=seed['old'];hist=[0];gain=41340*ell
    for a in seed['on']:hist.append(hist[-1]+a)
    cap=t*A2;peak=round(Fraction(seed['peak_prior'])*A);g=err=0
    for k,e,f,r in frame():
        x,y,z,d=advance(*X,I,e,41340*10**6)
        X=advance(*X,I,e,gain)
        peak=max(peak,abs(X[-1]))
        x1=30*f[0]-3*x+20670;x2=30*f[1]-3*y+20670;x3=30*f[2]-3*z+20670
        pool=[]
        for m,(a,b,c,p,q,h,u,v,w),j in moves[I]:
            i1=x+(x1-a-p*d)//41340-r[0]
            i2=y+(x2-b-q*d)//41340-r[1]
            i3=z+(x3-c-h*d)//41340-r[2]
            s1=d+(22-u*x-v*y-w*z)//44
            pool.append((600*(i1*i1+i2*i2+i3*i3)+480*s1*s1,m,j))
        best=min(pool)[0]
        m,score,I=min((a,v,j) for v,a,j in pool if v-best<=cap)
        hist.append(hist[-1]+m);g=max(g,score-best)
        if k>=2000:
            meas=advance(*X,I,f,gain)
            err+=sum((u-v)**2 for u,v in zip(meas[:3],r))
    peak=max(peak,abs(meas[-1]))
    assert len(hist)==4001 and max(b-a for a,b in zip(hist,hist[2000:]))==M
    assert -(-(peak*10**9)//A)==Dhi,(ell,'D')
    assert low*6000*A2<=err*10**12<=up*6000*A2,(ell,'RMSE')
    assert gl*A2<=g*10**9<=gh*A2,(ell,'g')
    return ell
def work(workers):
    with gzip.open(here/'repair.csv.gz','rt') as f:
        r=csv.reader(f);next(r)
        tests=[tuple(map(int, [z[2],z[3],*z[6:12]])) for z in r if not z[5]]
    assert len(tests)==7981 and {t[0] for t in tests}=={9327}
    assert {a[1] for a in tests}==set(range(700000,1300001,100))|set(range(1255000,1257001))
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        for j,e in enumerate(p.map(check,tests,chunksize=8),1):
            assert e==tests[j-1][1]
            if j%500==0:print(j,e,round(time.monotonic()-start),flush=True)
    print('recomputed',len(tests),flush=True)
if __name__=='__main__':work(int(sys.argv[1]) if len(sys.argv)>1 else 2)
