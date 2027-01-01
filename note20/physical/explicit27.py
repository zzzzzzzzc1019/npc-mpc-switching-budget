from decimal import Decimal as N,getcontext,ROUND_CEILING
from itertools import product
from collections import deque,Counter
import time,hashlib,math
getcontext().prec=42
sq=N(2)/3
U=N(10000)*sq.sqrt()
P=N('3.14159265358979323846264338327950288419716939937510582')
def cos(t):
 t=((t+P)%(2*P))-P
 y=N(1);x=N(1)
 for j in range(1,70):
    y*=-t*t/(2*j*(2*j-1));x+=y
    if abs(y)<N('1e-48'):break
 return x
grid=[]
for t in range(1000):
 a=U*cos(P*t/1000);b=U*cos(P*(N(t)/1000-sq));grid.append((a,b,-a-b))
grid+= [tuple(-i for i in g) for g in grid]
ref=[tuple(i/100 for i in g) for g in grid]
a0=N('.829516');fac=N(1)/1378;code=list(product([-1,0,1],repeat=3))
leg=[[(k,sum(abs(a-b) for a,b in zip(p,q))) for k,p in enumerate(code) if all(abs(a-b)<2 for a,b in zip(p,q))] for q in code]
curr=N(1)/44
mat=[]
for a,b,c in code:
    v=tuple(9000*q for q in (a,b,c));m=sum(v)//3
    n=abs(a)+abs(b)+abs(c)
    mat.append((v[0]-m,v[1]-m,N(3*abs(a)-n)/6,N(3*abs(b)-n)/6,N(abs(a)-abs(c))/44,N(abs(b)-abs(c))/44))

import numpy as np
dr=np.array(code,dtype=np.int64)
vec=dr[:,2,None]-dr[:,:2]
dif=abs(dr[:,None,:]-dr[None,:,:])
vpen=dif.sum(axis=2)
ok=dif.max(axis=2)<=1
sc=10**6
ell=700
def centers(t,H):
    s=[(N(0),N(0))]
    for k in range(t,t+H-1):
        x=grid[k%2000];z=grid[(k+1)%2000]
        s.append(tuple(s[-1][i]+((999000+13780*ell)*(x[i]-x[2])-13780*ell*(z[i]-z[2]))/9000000000 for i in range(2)))
    u=[sum(x[i] for x in s) for i in range(2)]
    return np.array([[[int(((p[j]*H-u[j]+i)*sc/H).to_integral_value()) for j in (0,1)] for i in range(H)] for p in reversed(s)],dtype=np.int64)
def norm2(a,b):return a*a+b*b-a*b
def rev(Z,nu=80000,bound=None):
    H,W,_=Z.shape;PEN=nu*sc
    lim=10**15;assert bound<lim//4
    pen=PEN*vpen
    pen[~ok]=lim
    offset=(Z+sc//2)//sc
    rr=Z-sc*offset
    sp=np.array(list(product((-1,0,1),repeat=2)))
    low=norm2(rr[:,:,None,0]-sp[None,None,:,0]*sc,rr[:,:,None,1]-sp[None,None,:,1]*sc).min(axis=-1)
    future=np.cumsum(low[::-1],axis=0)[::-1]-low
    rt=math.ceil(math.sqrt(4*bound/3/sc**2)+1);side=2*rt+1
    pos=np.array(list(product(range(-rt,rt+1),repeat=2)))
    cost=norm2(rr[0,:,None,0]-pos[None,:,0]*sc,rr[0,:,None,1]-pos[None,:,1]*sc)
    ix,pi=np.nonzero(cost<bound-future[0,:,None])
    val=cost[ix,pi];co=pos[pi]+offset[0,ix]
    # reverse transit, keep velocity label new state
    for r in range(1,H):
        if not len(ix):return bound
        if r==1:j=val[:,None]
        else:
            # uniform legal penalty table, explicit direct min over 27 predecessors
            j=np.empty((len(ix),27),dtype=np.int64)
            for k in range(0,len(ix),2048):
                cells=val[k:k+2048,None,:]+pen[None,:,:]
                j[k:k+2048]=cells.min(axis=2)
        cx=co-offset[r,ix]
        c0=sc*(cx[:,0,None]+vec[None,:,0])-rr[r,ix,0,None]
        c1=sc*(cx[:,1,None]+vec[None,:,1])-rr[r,ix,1,None]
        ad=j+norm2(c0,c1)
        if r==H-1:return min(bound,int(ad.min()))
        ko,sd=np.nonzero(ad<bound-future[r,ix,None]);after=co[ko]+vec[sd]
        ix=ix[ko];d=after-offset[r,ix]+rt
        if len(d)==0:return bound
        assert d.min()>=0 and d.max()<side
        pack=(ix*side+d[:,0])*side+d[:,1];ids,idx,rev=np.unique(pack,return_index=True,return_inverse=True)
        val=np.full((len(ids),27),lim,dtype=np.int64)
        np.minimum.at(val,(rev,sd),ad[ko,sd])
        ix=ix[idx];co=after[idx]
    raise RuntimeError()
def one(t=1,H=50,nu=80000,slice0=192,target0=190000,delay=0):
    tt=time.time()
    cent=centers(t,H);best=H*(target0*sc+nu*888500);initial=best
    for k in range(0,H*H,slice0):
        tic=time.perf_counter()
        idx=np.arange(k,min(H*H,k+slice0))
        arr=np.stack((cent[:,idx//H,0],cent[:,idx%H,1]),axis=2)
        b=rev(arr,nu,best)
        if b<best:best=b
        if delay:time.sleep((time.perf_counter()-tic)*delay)
    return best,best==initial,round(time.time()-tt,3)

grid=[(w[1],w[2],w[0])for w in grid]
ell=750
for phase in (36,20):
    vs=[];hits=0;start=time.perf_counter()
    for t in range(phase,1000+phase,50):
        z,c,time0=one(t,H=50,nu=80000,slice0=250,target0=188000,delay=0)
        vs.append(z);hits+=int(c)
        if len(vs)%10==0:print('progress',phase,len(vs),2*sum(vs),hits,round(time.perf_counter()-start))
    print('done',phase,2*sum(vs),hits,vs[:2])

    assert hits==0 and 2*sum(vs)=={36:394118622114486,20:394128803825936}[phase]
