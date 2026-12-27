"""Outer cover of every closed inductance neighbourhood of a retained grid.
All decisions and certificates are integer or rational. The gain deviation
is kept constant across time. Forks retain both near-tie continuations.
Uses the Note 6 interval arithmetic and Note 13 Taylor lemmas.
"""
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
import csv,sys,time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'note13'))
from tube import candidate,zero,Z,Q,U,ceil
from verify import read,step,rotate,opts,mag,S,add,diff,enclose
if not __debug__:raise RuntimeError('Enable assertions')
delta=F(8,10**7)
head='j q forks path startTick endTick M Dhi_nV mseLo_e12 mseHi_e12'.split()

@lru_cache(None)
def sources():
    _,_,_,e,r,*_=read();out=[]
    for k in range(30,4000):
        y=rotate(e);r=rotate(r)
        out.append((e,y,rotate(r)))
        e=y
    return out

def extend(x,d,u,h,R,s,e,V,ell,gain):
    nx,nd=step(x,d,s,e,V,gain)
    du,dh=step(u,h,s,zero,Z,gain)
    R=ceil(1000005*R,1000000)+ceil((sum(map(mag,u))+5*mag(h))*ell.denominator,13780*ell.numerator)
    nu=[add(a,diff(b,c)) for a,b,c in zip(du,nx,x)]
    return nx,nd,nu,dh,R

def restrict(A,B,l,r):
    # A is a proposed minimizer. B-A must be nonnegative. Ties relaxed.
    if B[3]==A[3]:return l,r
    g=B[0][1]-A[0][0]
    sl,sr=diff(B[1],A[1]); c=B[2]+A[2]
    # common linear upper bound valid over both signs, ticks z=theta*Q
    w=max(abs(l),abs(r))
    t=g*Q*Q+c*w*w+(sr-sl)*w*Q
    b=sl*Q
    # z is real. Enclose each endpoint OUTWARD even between adjacent ticks.
    if b<0:r=min(r,ceil(t,-b))
    elif b>0:l=max(l,(-t)//b)
    elif t<0:return 1,0
    return l,r

def candidates(rows,l,r):
    pivot=min(rows,key=lambda x:x[0][1])
    possible=[]
    for a in rows:
        ll,rr=restrict(a,pivot,l,r)
        if ll<=rr:possible.append((a,ll,rr))
    if len(possible)==1:
        yield possible[0]
        return
    for a,ll,rr in possible:
        for b in rows:
            ll,rr=restrict(a,b,ll,rr)
            if ll>rr:break
        if ll<=rr:yield a,ll,rr

def cover(j,q=7054,verbose=False,*,v100=90,radius=delta):
    ell=F(j,1000)
    lo=max(F(7,10),ell-radius);hi=min(F(13,10),ell+radius)
    l=((ell/hi-1)*Q)//1;r=-((1-ell/lo)*Q//1)
    assert -U<=l<=0<=r<=U and F(7,10)<=lo<=hi<=F(13,10)
    gain=enclose(1/ell)
    x,d,s,e,_,V,ms,prior=read()
    peak=max(prior,mag(step(x,d,s,e,V,gain)[1]))
    assert peak<=8*S and len(ms)==30
    initial=(x,d,zero,Z,0,s,ms,sum(ms),0,peak,0,0,l,r,())
    pending=[(30,initial)]
    finished=[]
    while pending:
        first,state=pending.pop()
        x,d,u,h,R,s,ms,count,M,peak,sslo,sshi,l,r,path=state
        for k in range(first,4000):
            e,ne,ref=sources()[k-30]
            px,pd=step(x,d,s,e,V);pu,ph=step(u,h,s,zero,Z)
            R2=ceil(103*R,100)
            scores=[candidate(px,pd,pu,ph,t,ne,ref,V,m,v100,q,R2) for t,m in opts[s]]
            poss=list(candidates(scores,l,r))
            if not poss:break # empty outer interval for this continuation
            x,d,u,h,R=extend(x,d,u,h,R,s,e,V,ell,gain)
            for z,(a,ll,rr) in enumerate(poss[::-1]):
                t,m=a[3:];w=max(-ll,rr)
                cc=count+m-(ms[k-2000] if k>=2000 else 0)
                # Physical k+2 from the already propagated k+1 plant.
                xx,dd,uu,hh,RR=extend(x,d,u,h,R,t,ne,V,ell,gain)
                dv=mag(dd)+ceil(mag(hh)*w,Q)+ceil(10*RR*w*w,Q*Q)
                L,H=sslo,sshi
                if k>=2000:
                    for y,f,b in zip(xx,uu,ref):
                        err=diff(y,b)
                        rad=ceil(mag(f)*w,Q)+ceil(RR*w*w,Q*Q)
                        L+=max(0,err[0]-rad,-err[1]-rad)**2
                        H+=(mag(err)+rad)**2
                pp=path+((k,t),) if len(poss)>1 else path
                if verbose and len(poss)>1:print('fork',k,t,ll,rr)
                if z+1<len(poss):
                    pending.append((k+1,(x,d,u,h,R,t,ms+[m],cc,max(M,cc),max(peak,dv),L,H,ll,rr,pp)))
                else:
                    s=t;ms.append(m);count=cc;M=max(M,cc);peak=max(peak,dv)
                    sslo,sshi,l,r,path=L,H,ll,rr,pp
        else:
            assert len(ms)==4000
            desc='|'.join('%d:%d'%pair for pair in path) or '-'
            den=6000*S*S//10**12
            row=(j,q,len(path),desc,l,r,M,ceil(peak*10**9,S),sslo//den,ceil(sshi,den))
            finished.append(row)
            if verbose:print('leaf',*row,flush=True)
    assert finished
    # No gap in the union of the outward supersets (necessary, not the proof).
    at=((ell/hi-1)*Q)//1
    for left,right in sorted((z[4],z[5]) for z in finished):
        assert left<=at
        at=max(at,right)
    assert at>=-((1-ell/lo)*Q//1)
    return sorted(finished)

def run(start=700,stride=1):
    assert 700<=start<=1300 and stride>=1
    t=time.monotonic();count=0
    w=csv.writer(sys.stdout,lineterminator='\n');w.writerow(head)
    for j in range(start,1301,stride):
        a=cover(j);w.writerows(a);count+=1
        sys.stdout.flush()
        if count%25==0:print('checked',j,'elapsed',round(time.monotonic()-t,1),file=sys.stderr,flush=True)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
