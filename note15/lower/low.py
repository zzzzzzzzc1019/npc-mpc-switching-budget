"""Outer half-plane test for the small-v tail at a sequence of physical plants."""
from fractions import Fraction as F
from math import ceil,gcd
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('enable assertions')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/z) for z in ['confirm','tail','port_tail']]
import dualcheck as d
from cones import clip
def steps(p,order,j):
    _,m,lj,_,zj,_=j
    for i,n,_,ui,_,wi in order:
        if i==j[0]:continue
        p=clip(p,ui-lj,wi-zj,n-m)
        if not p:return []
    return p
def vbound(p):return min(F(v,t) for t,v,q in p)
def qbounds(p):
    rs=[F(q,t) for t,v,q in p]
    return min(rs),max(rs)
def first():
    e,g,r=d.sources()[0]
    row=d.cells(d.x0,d.h0,d.s0,e,g,r)
    x,h=d.step(d.x0,d.h0,d.s0,e,10000)
    _,h1=d.step(x,h,d.s0,g,10000)
    assert d.s0==10 and (h1[0]>8*d.S or h1[1]<-8*d.S)
    _,m,_,u,_,z=next(r for r in row if r[0]==10)
    assert m==0
    lines=[(F(u-l,n),F(z-t,n)) for i,n,l,_,t,_ in row if i!=10]
    upper=[ceil(max(coefs)) for coefs in zip(*lines)]
    print('q <=',upper,'(affine envelope)')
    assert upper==[7940,15264]
def one(e4,tmax,cap,pool):
    old=[(d.x0,d.h0,d.s0,p) for p in pool]
    visits=0
    for k,(e,g,r) in enumerate(d.sources(),30):
        nxt=[]
        for x,h,s,p in old:
            visits+=1
            xx,hh=d.step(x,h,s,e,e4)
            if hh[0]>8*d.S or hh[1]<-8*d.S:continue
            row=d.cells(x,h,s,e,g,r)
            order=sorted(row,key=lambda r:r[3]*p[0][0]+r[5]*p[0][1]+r[1]*p[0][2])
            for j in order:
                a=j[0]
                _,dh=d.step(xx,hh,a,g,e4)
                if dh[0]>8*d.S or dh[1]<-8*d.S:continue
                poly=steps(p,order,j)
                if poly:nxt.append((xx,hh,a,poly))
        old=nxt
        if not old or len(old)>cap or k>=tmax:break
    return [z[-1] for z in old],k,visits
def sweep(v,seq,cap=2000):
    y=ceil(7940+15264*v)
    pool=[[(1,0,0),(v.denominator,v.numerator,0),(v.denominator,v.numerator,y*v.denominator),(1,0,y)]]
    for i,k in seq:
        pool,end,n=one(i,k,cap,pool)
        p=pool
        if not p:
            print('EXCLUDED up to',v,'at',i,end,n,flush=True)
            return v
        low=min(vbound(a) for a in p);u=min(qbounds(a)[0] for a in p);w=max(qbounds(a)[1] for a in p)
        print(i,end,n,len(p),d.scaled(low),round(float(u),4),round(float(w),4),flush=True)
        if len(p)>cap:break
    return low
if __name__=='__main__':
    first()
    v=F(sys.argv[1]) if len(sys.argv)>1 else F('0.01')
    nums=[int(i) for i in sys.argv[2:]] or [13000,7000,10000,11000,12000,8000,9000,7500,8500,9500,10500,11500,12500]
    sweep(v,[(i,100) for i in nums])
