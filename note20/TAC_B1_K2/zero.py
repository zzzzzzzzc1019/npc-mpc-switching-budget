import audit_k2 as au
from audit_k2 import Q,R,E,options,D,past,x0
import time,math,hashlib
from fractions import Fraction as Fr
K=10**6
DD=D*K; v=829516

def kids(x,j,k,rho):
    rr=options(x,j,k+160)
    v0={i:(t[0]*K+t[2]*v,t[1]*K+t[3]*v) for i,(m,y,t)in rr.items()}
    s=min(v0,key=lambda s:v0[s][1])
    assert min(t[0]for i,t in v0.items()if i!=s)>v0[s][1]
    m,y,t=rr[s]
    if k<2: print('turn',k,s,m,y[2]/Q)
    return [(0,0,s,m,y,t[0],t[1])]
from collections import deque
def extend(tag,maxh,seq,H=4000):
    rho=int(Fr(maxh)*DD);x=x0;j=15;mq=deque(past);m=sum(past);mb=0;full=0;d=0;energy=0;ec=deque();pk=0;firstfail=None;imax=0
    for k in range(H):
        ks=kids(x,j,k,rho)
        i=seq(k)
        gl,gu,j,me,x,l,u=ks[-int(i)]
        energy+=u;ec.append(u)
        if len(ec)>2000:energy-=ec.popleft()
        m+=me;mb=max(mb,m)
        if k>=1999:
            if energy>pk:pk=energy;imax=k
            full=max(full,m)
        mq.append(me);m-=mq.popleft();d=max(d,abs(x[2])+R)
        if firstfail==None and (pk*625>6000*1296*D or d>8*Q or mb>1777):firstfail=k
        if k+1 in (2000,4000):
            print(tag,k+1,full,mb,d/Q,math.sqrt(pk/D/6000),imax,firstfail)
extend('zero','0',lambda k:False)
