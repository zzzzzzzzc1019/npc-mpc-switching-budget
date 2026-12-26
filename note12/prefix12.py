"""Ordered prefix traversal for sweep12.py."""
import sys,time
from pathlib import Path
from collections import Counter
from fractions import Fraction
from math import sqrt
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'note11'))
from orbit import D,X,H,A,E,ON,P,advance,rise,sources,allow
from benchmark import dataset
if not __debug__:raise RuntimeError('Assertions required')
N,B,VM,HORIZ=2000,1777,8,4000
def parts(lo,hi,row,unit,err):
    # Affine functions of integer q. Endpoints checked with strict separation.
    while lo<=hi:
        best,m,t,d,se=min(row,key=lambda a:a[0]+lo*unit*a[1])
        right=hi
        if lo<hi:
            for z,n,j,_,_ in row:
                if n<m:right=min(right,(z-best)//((m-n)*unit))
        assert lo<=right<=hi
        for z,n,j,_,_ in row:
            if j!=t:
                x=lo if n>=m else right
                assert z-best+(n-m)*x*unit>2*err,(x,j,t)
        yield lo,right,m,t,d,se
        lo=right+1
def leaves(v,limit,scale=100000,start=0,split=None):
    a,den=v.numerator,v.denominator
    unit=den*D*D*10000//scale
    assert scale*unit==den*D*D*10000 and 0<v<=Fraction(3,2)
    y=advance(X,H,A,E)[1]
    peak=max(abs(y)+10*rise(1),int(P*D)+1)
    assert peak<=VM*D and len(ON)==30
    source=sources()
    stack=[(start,limit,30,X,H,A,ON.copy(),sum(ON),0,peak,0,0)]
    costs=Counter()
    t0=time.monotonic()
    while stack:
        lo,hi,k,x,h,s,hist,mwin,M,pk,sse,rse=stack.pop()
        while k<HORIZ:
            e,ne,ref,b=source[k-30]
            x,h=advance(x,h,s,e)
            row=[]
            for t,m in allow[s]:
                xp,d=advance(x,h,t,ne)
                u=xp[0]-ref[0]; r=xp[1]-ref[1]; f=xp[2]-ref[2]
                assert max(abs(u),abs(r),abs(f),abs(d))<10**5*D and 10*b<D
                se=u*u+r*r+f*f
                row.append((6*(den*se+a*d*d),m,t,d,se))
            costs['nodes']+=1
            costs['candidateScores']+=len(row)
            costs['separateUntilFail']+=hi-lo+1
            opts=list(parts(lo,hi,row,unit,6*den*5*10**6*b*D))
            if split is not None:
                for option in opts[1:]:
                    assert option[0] not in split
                    split[option[0]]=k
            tail=mwin-(hist[k-N] if k>=N else 0)
            more=[]
            for l,hq,m,t,d,se in opts:
                w=tail+m
                pp=max(pk,abs(d)+10*b)
                assert pp<=VM*D or abs(d)-10*b>VM*D
                e2=sse+(se if k>=2000 else 0)
                re=rse+(5*10**6*b*D if k>=2000 else 0)
                mm=max(M,w)
                reason=('M' if w>B else '')+('V' if pp>VM*D else '')
                if reason or k==HORIZ-1:
                    costs['leafSteps']+=k-29
                    costs['leaves']+=1
                    costs['leaf_'+(reason or 'ok')]+=1
                    costs['codes_'+(reason or 'ok')]+=hq-l+1
                    yield l,hq,k,reason,mm,pp,e2,re
                else:more.append((l,hq,t,m,w,mm,pp,e2,re))
            if not more:break
            for l,hq,t,m,w,mm,pp,e2,re in reversed(more[1:]):
                stack.append((l,hq,k+1,x,h,t,hist+[m],w,mm,pp,e2,re))
            lo,hi,s,m,mwin,M,pk,sse,rse=more[0]
            hist.append(m)
            k+=1
        if costs['leaves']//100>costs['last']:
            costs['last']=costs['leaves']//100
            print('progress',v,costs['leaves'],costs['nodes'],round(time.monotonic()-t0,1),flush=True)
    del costs['last']
    print('work',v,scale,'elapsed',round(time.monotonic()-t0,2),dict(costs),flush=True)
