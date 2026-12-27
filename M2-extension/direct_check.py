"""Extra endpoint audit for 1144 selected fixed-inductance trials.
Read the index and summary bands only. Independently recompute states with
Note 6 interval operators on a 10**36 scale. Require strict action gaps,
count and voltage agreement, and full inclusion in the archived loss band.
No calls to the Note 12 forward-error trace during these checks.
"""
from pathlib import Path
import sys,time
repo=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(repo/'M2-extension'));sys.path.insert(0,str(repo/'note6'))
from front import bounds,all_known,WIN,SECOND,challenger,rows,CODES,cutrows,F
from verify import step,read,opts,diff,enclose,S,mag,rotate
def checks():
 seen=bounds(list(all_known()),[WIN,SECOND])[1]
 cases={}
 def add(n,q,e,m,d,a,b,k=3999,bad='',force=False):
    if force or m>=1760 or d>=7900000000 or a>=4900000000000:
        cases[n,q,e]=(m,d,a,b,k,bad)
 for (v,q),rec in seen.items():
    for e,z in rec.items():add(v,q,e,*z[6:])
 for e,m,d,a,b in challenger():add(105,7393,e,m,d,a,b)
 for e,q,r,m,d,a,b in rows():
    for p in CODES:
        if q<=p<=r:add(95,p,e,m,d,a,b)
 for n,q,e,r,k,bad,m,d,a,b in cutrows():add(n,q,e,m,d,a,b,k,bad,True)
 return sorted(cases.items())

def square(interval):
    a,b=interval
    return max(a,0,-b)**2,max(a*a,b*b)
def run(n,q,e,rec):
    mref,dref,lo,hi,stop,bad=rec
    if not __debug__:raise RuntimeError('Enable assertions')
    x,d,s,g,r,V,ms,peak=read()
    gain=enclose(F(10000,e))
    msum=sum(ms);ma=0;elow=ehigh=0
    peak=max(peak,mag(step(x,d,s,g,V,gain)[1]))
    for k in range(30,stop+1):
        pred,dp=step(x,d,s,g,V);x,d=step(x,d,s,g,V,gain)
        g=rotate(g);r=rotate(r);ref=rotate(r)
        rows=[]
        for a,turn in opts[s]:
            nxt,nd=step(pred,dp,a,g,V)
            sq=[square(diff(u,v)) for u,v in zip(nxt,ref)]
            vp=square(nd)
            left,right=(600*sum(t[i] for t in sq)+6*n*vp[i]+turn*q*S*S for i in (0,1))
            rows.append((left,right,a,turn))
        rows.sort()
        assert rows[0][1]<rows[1][0],(k,n,q,e,rows[:2])
        _,_,s,m=rows[0]
        msum+=m-(ms[k-2000] if k>=2000 else 0)
        ma=max(ma,msum);ms.append(m)
        xi,di=step(x,d,s,g,V,gain)
        peak=max(peak,mag(di))
        if ma>1777 or peak>8*S:
            assert bad and k==stop and ((ma>1777)==('M' in bad))
            assert (max(di[0],-di[1])>8*S)==('V' in bad)
        if k>=2000:
            for i,j in zip(xi,ref):
                a,b=square(diff(i,j));elow+=a;ehigh+=b
    assert bool(bad)==(ma>1777 or peak>8*S)
    assert ma==mref and -(-peak*10**9//S)==dref,(n,q,e,ma,mref,peak,dref)
    if not bad:
        den=6000*S*S//(10**12)
        assert lo*den<=elow<=ehigh<=hi*den,(n,q,e,lo,hi)
def main(s=0,t=1):
    assert 0<=s<t
    all_cases=checks()
    assert len(all_cases)==1144
    z=all_cases[s::t];start=time.monotonic()
    print('start',s,t,len(z))
    for i,(p,r) in enumerate(z):
        run(*p,r)
        if i%25==0:print(i,p,round(time.monotonic()-start,2))
    print('complete',s,t,len(z),round(time.monotonic()-start,2))
if __name__=='__main__':main(*map(int,sys.argv[1:]))
