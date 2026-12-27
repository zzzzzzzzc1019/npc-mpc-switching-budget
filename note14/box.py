"""Independent outward proof of four missed E3 hard failures.
A sufficient common command prefix, not an exact failure component.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note13'))
from tube import read,enclose,F,step,scale,add,diff,zero,Z,rotate,opts,ceil,candidate,mag,bracket,Q,U,S
if not __debug__:raise RuntimeError('Keep assertions enabled')
def forced_e(e6,lo=9300,hi=9300,anchor=9300):
    assert 0<=lo<=anchor<=hi and F(7,10)<=F(e6*Q,10**6*(Q+U)) and F(e6*Q,10**6*(Q-U))<=F(13,10)
    x,d,s,e,r,V,ms,_=read()
    gain=enclose(F(10**6,e6))
    u,h,R=zero,Z,0
    guards=[]
    for k in range(30,4000):
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        px,pd=step(x,d,s,e,V)
        pu,ph=step(u,h,s,zero,Z)
        R2=ceil(103*R,100)
        scores=[candidate(px,pd,pu,ph,t,ne,ref,V,m,80,0,R2) for t,m in opts[s]]
        best=min(scores,key=lambda z:z[0][1])
        chosen=min((p for p in scores if (p[0][1]-best[0][1])*600<=anchor*S),
                   key=lambda z:(z[4],z[0][1],z[3]))
        _,_,_,t,m=chosen
        def guard(p,q,offset):
            a,b,c,j,_=p;A,B,C,i,_=q
            low,high=add(diff(a,A),enclose(F(offset,600)))
            l,r=diff(b,B)
            assert low>0,(k,i,j,offset)
            guards.append((low,high,l,r,c+C,k,i,j))
        for other in scores:
            if other[3]==t:continue
            if other[4]==m:
                guard(other,chosen,0)
            elif other[4]<m:
                guard(other,best,-hi)
                guard(other,chosen,lo)
            else:guard(other,chosen,lo)
        ms.append(m)
        count=sum(ms[-2000:])
        if count>1777:
            assert len(ms)==k+1 and k>=1999
            return guards,k,count
        nx,nd=step(x,d,s,e,V,gain)
        nu,nh=step(u,h,s,zero,Z,gain)
        R=ceil(1000005*R,1000000)+ceil((sum(map(mag,u))+5*mag(h))*10**6,13780*e6)
        u=[add(v,diff(y,z)) for v,y,z in zip(nu,nx,x)]
        h=nh;x,d,s,e=nx,nd,t,ne
    raise ValueError('No overrun')
def report(center,lo,hi,anchor=9300):
    guards,k,M=forced_e(center,lo,hi,anchor)
    l=bracket(guards,1)[0];r=bracket(guards,-1)[0]
    a=F(center*Q,10**6*(Q+l));b=F(center*Q,10**6*(Q-r))
    assert a<F(center,10**6)<b
    for sg,z in [(1,l),(-1,r)]:
        for L,H,c,d,v,*_ in guards:
            assert L>0 and L*Q**2+z*((c if sg==1 else -d)*Q-z*v)>0
    print(center,(lo,hi),'first M',k,M,'theta ticks',l,r,'inner ell x 1e12',
          -(-a*10**12//1),b*10**12//1,flush=True)
    return -(-a*10**12//1),b*10**12//1,k,M
if __name__=='__main__':
    for t in [(1255422,9299,9304),(1255723,9293,9301),(1256080,9300,9300),(1256146,9289,9302)]:
        report(*t)
