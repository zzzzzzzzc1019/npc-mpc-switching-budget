if not __debug__: raise RuntimeError("Enable assertions")
import math,numpy as np,time
from itertools import product
from fractions import Fraction as F
A=10**33
def arc(m):
    p=sum((F((-1)**i,(2*i+1)*m**(2*i+1)) for i in range(33)),F())
    return p - F(1,67*m**67),p
x,y=arc(5);u,v=arc(239)
pii=3141592653589793238462643383279502
assert F(pii,A)<16*x-4*v<16*y-4*u<F(pii+1,A)
mag=math.isqrt(200000000*A*A//3)
def cosine(j):
    j=min(j%6000,(-j)%6000)
    if j>1500:return -cosine(3000-j)
    z=j*pii//3000
    c=A
    for i in range(21,0,-1):c=A-c*z*z//((2*i-1)*2*i*A*A)
    return mag*c//A
assert F(1571,1000)**44/F(math.factorial(44))<1/A
# max angle error 1.5/A, rounded nested terms <= cosh(1.571)/A < 3/A, Taylor <1/A
Zg=[tuple(cosine(3*t+j)for j in (0,-2000,2000)) for t in range(2000)]
assert all(tuple(-q for q in Zg[t])==Zg[t+1000] for t in range(1000))

from pathlib import Path
from itertools import product
S=list(product((-1,0,1),repeat=3))
fac=10**6*A*A;# F = sum current error squared + v*d**2, scaled by fac
cert=fac//10**12
old=list(map(int,Path(__file__).with_name("k2_history.txt").read_text().split()))
legal=[[(u,sum(abs(r-s)for r,s in zip(S[j],c))) for u,c in enumerate(S) if max(abs(r-s) for r,s in zip(S[j],c))<=1]for j in range(27)]
turns=[dict(legal[a])[b]for a,b in zip(old,old[1:])]
rem=[sum(turns)]
for m in turns:rem.append(rem[-1]-m)
def probe(t,x,n):
    i=x[:3];d=x[3];assert abs(sum(i))<=12000
    g=Zg[(160+t)%2000];r=Zg[(161+t)%2000]
    choices=[]
    for s,m in legal[n]:
        q=S[s];w=[18000*A*k+abs(k)*d for k in q];total=sum(w)
        # use all three line currents; round to nearest
        ip=tuple(b+(30*e-3*b-15*v+5*total+20670)//41340 for b,e,v in zip(i,g,w))
        dp=d+(sum(c for l,c in zip(q,i)if l)+22)//44
        e=tuple(v-(u+50)//100 for v,u in zip(ip,r))
        x2=e[0]*e[0]+e[1]*e[1]+e[2]*e[2]
        f=1000000*x2+829516*dp*dp
        assert f<10000*fac
        choices.append((m,f,s,(*ip,dp),x2))
    return sorted(choices)
def bfs(rad,limit=2000000,pause=.7,witness=None):
    start=time.perf_counter()
    tocheck=[((68*A,A*18//10,-698*A//10,-7994*A//1000),15,0,0,0,0,0,())];tt=start
    records=0
    eps=int(F(rad)*fac)
    for t in range(2000):
        level=[]
        for st,last,worst,peak,m0,err,l0,idx in tocheck:
            aa=probe(t,st,last);records+=1
            if records%1000000==0:print('BFS',records,t,len(tocheck),round(time.perf_counter()-start),flush=True)
            if records>limit:raise RuntimeError("incomplete search")
            if pause and not records%2000:
                time.sleep(pause*(time.perf_counter()-tt))
                tt=time.perf_counter()
            base=(48 if t==0 else 125 if t==1 else 14)*fac
            hi=base+(eps if t>1 else 0)
            g=min(p[1] for p in aa)
            # scan lex order. Record only running minima; stop at the nominal winner.
            pre=10**50*fac
            for z,(m,f,s,y,cost) in enumerate(aa):
                if f-g>hi+cert*2: continue
                if f>pre+2*cert:continue
                assert all(abs(q[1]-f)>2*cert for q in aa if q[0]==m and q[2]!=s)
                assert abs(f-g-hi)>2*cert and abs(f-g-base)>2*cert and abs(f-pre)>2*cert
                if f<pre:
                    pre=f
                    change=f-g>base
                    if witness is None or (witness.get(t,-1)==s if change else t not in witness):
                        cnt=m0+m
                        level.append((y,s,max(worst,rem[t]+cnt),max(peak,abs(y[3])),cnt,err+cost,max(l0,f-g-base),idx+((t,s),) if change else idx))
                if pre<g+base:break
        assert level
        tocheck=level
    print('second',rad,len(tocheck),records,max(a[2] for a in tocheck),max(a[3]for a in tocheck)/A,max(a[4] for a in tocheck),round(time.perf_counter()-start,2))
    def show(a):print(round(a[6]/fac,16),a[2],a[3]/A,a[4],math.sqrt(a[5]/(6000*A*A)),a[7])
    show(min(tocheck,key=lambda p:p[5]));show(max(tocheck,key=lambda p:p[5]))
    print('mindev',min((a[6]/fac for a in tocheck if a[6]),default=0))
    for p in ('.02','.04','.06','.08','.10'):
        if F(p)>F(rad): break
        sg=[i for i in tocheck if i[6]<=int(F(p)*fac)]
        if sg:print(p,len(sg),math.sqrt(max(i[5] for i in sg)/(6000*A*A)))
    return tocheck


if __name__=='__main__':
    out=bfs('.1461',limit=7000000,pause=0)
    if out:
        fail=[vv for vv in out if vv[2]>1777 or vv[3]>A*8 or vv[5]*625>1296*6000*A*A]
        assert len(out)==28469 and len(fail)==1
        print('tail',len(fail),min(i[6] for i in fail)/fac)
        for rad in ('.14','.146046901','.146046902'):
            ok=[i for i in out if i[6]<=F(rad)*fac]
            print('radius',rad,len(ok),math.sqrt(max(i[5]for i in ok)/(6000*A*A)))
