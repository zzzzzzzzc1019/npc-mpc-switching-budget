"""D2 mismatch at the two endpoints of T2. Update the plant with the
actual gain, predict with the nominal gain. No voltage or budget filtering.
"""
from verify import *
from note6.verify import read
from collections import deque
from dispatch import choose

def test(ell,use_e):
    i,d,s,e,r,V,history,prior=read()
    gain=enclose(1/ell)
    q=deque(history);balance=sum(q)
    v=F('.4');w=F('.004780821655');eps=F('.0019')
    peak=0;D=prior;lower=0;ss=[];fire=None
    for k in range(30,4000):
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        R=row(step(i,d,s,e,V),s,ne,ref,V)
        f={a:score(y,v) for a,y in R.items()}
        if k==184 and use_e=='timed':
            base=min(g[1] for g in f.values())
            t=min((z[2],f[a][1],a) for a,z in R.items()
                  if f[a][1]-base<=U*eps)[2]
            assert strict(R,t,'E',v,eps)
        else:
            t=min(R,key=lambda a:f[a][1]+R[a][2]*w*U/6)
            assert strict(R,t,'W',v,w)
        if use_e in ('gap','tol') and fire is None:
            pair=choose(R,t,f,w,use_e)
            if pair is not None:
                s0,u=pair
                low=f[u][1]-f[t][0];high=f[s0][0]-f[t][1]
                assert strict(R,u,'E',v,F(low+high,2*U))
                fire=(k,t,u);t=u
        if k==184:at=t
        m=R[t][2]
        i,d=step(i,d,s,e,V,gain)
        y,h=step(i,d,t,ne,V,gain)
        err=[diff(a,b) for a,b in zip(y,ref)]
        ss.append(total(times(a,a) for a in err))
        D=max(D,mag(d),mag(h));lower=max(lower,d[0],-d[1],h[0],-h[1])
        q.append(m);balance+=m
        if len(q)==2000:
            peak=max(peak,balance)
            balance-=q.popleft()
        e=ne;s=t
    assert D<=8*S or lower>8*S
    print(ell,use_e,fire,'ID184',at,peak,'D <=',float(F(D,S)),
          'last',show_rms(scale(total(ss[-2000:]),1,1000)),flush=True)
    return at,peak,D
if __name__=='__main__':
    for ell in (F(7,10),F(1),F(13,10)):
        for flag in ('base','timed','gap','tol'):
            a,m,d=test(ell,flag)
            if ell==1:assert (a,m)==((19,1777) if flag!='base' else (20,1787))
    print('PASS')
