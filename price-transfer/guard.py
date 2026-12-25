"""Command-budget comparison on all eight centres of Note 11.
Python 3.10+, run without -O. One old command is latched. The time of
commanded gate changes, not gate losses or physical conduction, is counted.
"""
from verify import *
from note6.verify import read
from collections import deque

CASES=[
('.4','0.004819467198',1771),('.4','0.004780821655',1787),
('.8','0.005608407750',1760),('.8','0.005514495176',1783),
('.8','0.005547160235',1782),('1.5','0.007003416435',1787),
('1.5','0.007065069344',1762),('1.5','0.007015589192',1775)]

def run(v,w,mode,B=1777):
    i,d,s,e,r,V,history,prior=read()
    x=step(i,d,s,e,V)
    e=rotate(e);r=rotate(rotate(r))
    q=deque(history);balance=sum(q)
    peak=0;D=max(prior,mag(x[1]));lower=0;ss=[];actions=[];changes=[]
    overflow=0
    for k in range(30,4000):
        R=row(x,s,e,r,V)
        fs={a:score(y,v) for a,y in R.items()}
        def W(a):return fs[a][1]+R[a][2]*w*U/6
        target=min(R,key=W)
        assert strict(R,target,'W',v,w)
        cap=min(B-balance,3)
        t=target
        if mode!='plain':
            assert cap>=0
            if R[t][2]>cap:
                changes.append(k)
                legal={a:y for a,y in R.items() if y[2]<=cap}
                if mode=='limited-W':
                    t=min(legal,key=W)
                    assert strict(legal,t,'W',v,w)
                else:
                    assert mode=='threshold'
                    # At h_cap this is exactly E, with a unique F winner.
                    t=min(legal,key=lambda a:fs[a][1])
                    assert all(a==t or fs[t][1]<fs[a][0] for a in legal)
                    # Even switching among all three W replay levels may fail.
                    if 2*(fs[t][0]-min(f[1] for f in fs.values()))>w*U:
                        overflow+=1
        I,_,m,x=R[t];s=t
        actions.append(t);ss.append(I)
        D=max(D,mag(x[1]))
        z,h=x[1]
        lower=max(lower,z,-h)
        q.append(m);balance+=m
        if len(q)==2000:
            peak=max(peak,balance)
            balance-=q.popleft()
        e=rotate(e);r=rotate(r)
    if mode!='plain':assert peak<=B
    assert D<=8*S or lower>8*S
    z=total(ss)
    print(mode,peak,'d upper %.8f'%float(F(D,S)),'ok',D<=8*S,
          'RMSE',show_rms(scale(z,2,len(ss))),
          'interventions',len(changes),changes[:1],'outside',overflow,flush=True)
    return actions,peak,D,z,changes

if __name__=='__main__':
    for v,w,target in CASES:
        print(v,w,flush=True)
        a,b,c=[run(F(v),F(w),mode) for mode in ('plain','limited-W','threshold')]
        assert a[1]==target
        if target<=1777:assert a==b==c
        print('different decisions between guards',sum(i!=j for i,j in zip(b[0],c[0])),flush=True)
    print('PASS')
