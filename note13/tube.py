"""Two-sided gain brackets for maintaining the commands through a budget breach.
Uses only the public Note 6 seed and outward integer arithmetic. Python 3.10+.
Argument 1 = 100*v, argument 2 = code q, argument 3 = 10000*ell.
Optional argument 4: q upper endpoint. Optional argument 5: prefix end k.
Omitting the last argument stops at first M breach.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note6'))
from verify import read,step,rotate,diff,total,times,scale,add,enclose,opts,mag,F,S
if not __debug__: raise RuntimeError("Keep assertions enabled.")
Z=(0,0);zero=[Z]*3
# U is the maximum |theta| in ticks. The physical ell is ell0/(1+theta).
Q=10**15
U=10**11
assert U*10000==Q
def ceil(x,y):return -(-x//y)

def square(z,f,R):
    # Function = z + theta*f + remainder; remainder <= R*theta^2, in S units.
    a=times(z,z); b=scale(times(z,f),2,1)
    m=mag(f)
    c=ceil(m*m+R*(2*mag(z)+2*ceil(m*U,Q)+ceil(R*U*U,Q*Q)),S)
    return a,b,c

def candidate(x,d,u,h,t,ne,ref,V,m,n,q,R):
    i,y=step(x,d,t,ne,V)
    du,dh=step(u,h,t,zero,Z)
    p=[square(diff(a,r),f,R) for a,r,f in zip(i,ref,du)]
    a,b,c=square(y,dh,10*R)
    value=add(add(total(w[0] for w in p),scale(a,n,100)),enclose(F(m*q,600)))
    slope=add(total(w[1] for w in p),scale(b,n,100))
    return value,slope,sum(w[2] for w in p)+ceil(c*n,100),t,m

def forced(n,q,e4,qhi=None,stop=None,voltage=False,*,limits=None,require_pass=False):
    if qhi is None:qhi=q
    assert q<=qhi<=7800
    assert 30<=n<=150 and 4000<=q<=7800 and 7001<=e4<=12999
    assert F(7,10)<=F(e4*Q,10000*(Q+U)) and F(e4*Q,10000*(Q-U))<=F(13,10)
    x,d,s,e,r,V,ms,prior=read()
    gain=enclose(F(10000,e4))
    u,h,R=zero,Z,0
    guards=[]
    if require_pass:
        assert stop==3999 and not voltage
        assert 0<=prior<8*S and mag(step(x,d,s,e,V,gain)[1])<8*S
    for k in range(30,4000):
        if limits is not None:
            q,qhi=limits(k)
            assert 4000<=q<=qhi<=7800
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        px,pd=step(x,d,s,e,V)
        pu,ph=step(u,h,s,zero,Z)
        R2=ceil(103*R,100)
        scores=[candidate(px,pd,pu,ph,t,ne,ref,V,m,n,q,R2) for t,m in opts[s]]
        a,b,c,t,m=min(scores,key=lambda z:z[0][1])
        for A,B,C,j,mj in scores:
            if j==t:continue
            # Same forced states at every q. The worst margin is at an endpoint.
            dq=qhi-q if mj<m else 0
            low,hi=add(diff(A,a),enclose(F((mj-m)*dq,600)))
            sl,sr=diff(B,b)
            assert low>0,(k,t,j,q+dq)
            guards.append((low,hi,sl,sr,c+C,k,t,j))
        ms.append(m)
        count=sum(ms[-2000:])
        # Transition of the plant with the command already in the latch.
        nx,nd=step(x,d,s,e,V,gain)
        nu,nh=step(u,h,s,zero,Z,gain)
        # a=Pi |s| has norm <= sqrt(2/3). Use sum abs as bound on ||u||.
        R=ceil(1000005*R,1000000)+ceil((sum(map(mag,u))+5*mag(h))*10000,13780*e4)
        u=[add(v,diff(y,z)) for v,y,z in zip(nu,nx,x)]
        h=nh;x,d,s,e=nx,nd,t,ne
        if require_pass:
            assert count<=1777
            y=step(x,d,s,e,V,gain)[1]
            y1=step(u,h,s,zero,Z,gain)[1]
            for sign in (-1,1):
                left,right=diff(enclose(F(8)),scale(y,sign,1))
                sl,sr=scale(y1,-sign,1)
                assert left>0
                guards.append((left,right,sl,sr,11*R,k,-1,-1))
        if (stop is None and count>1777) or k==stop:
            assert len(ms)==k+1
            if voltage:
                # Physical d at k+2. Its update itself has no direct gain term.
                y=step(x,d,s,e,V,gain)[1]
                y1=step(u,h,s,zero,Z,gain)[1]
                sign=1 if y[0]>0 else -1
                left,right=diff(scale(y,sign,1),enclose(F(8)))
                assert left>0
                sl,sr=scale(y1,sign,1)
                guards.append((left,right,sl,sr,11*R,k,-1,-1))
            return guards,k,count,ms
    raise ValueError('No count violation. Give a prefix end to check commands only.')

def bracket(guards,side):
    assert side in (-1,1)
    # At +/- h ticks, lower margin a+b*h-c*h^2 is concave.
    # A strict upper violation at any one forced guard excludes this same prefix.
    inside=U;outside=U+1;gi=go=None
    for l,h,sl,sr,c,k,t,j in guards:
        b,B=(sl,sr) if side>0 else (-sr,-sl)
        if l*Q*Q+inside*(b*Q-c*inside)<=0:
            a=0;z=inside
            while z-a>1:
                i=(a+z)//2
                if l*Q*Q+i*(b*Q-c*i)>0:a=i
                else:z=i
            inside=a;gi=(k,t,j)
        if B>=0:continue
        # A sufficient, explicitly verified integer tick beyond the open-cell boundary.
        z=min(U,outside-1,(-B*Q)//(2*c) if c else U)
        if z<1 or h*Q*Q+z*(B*Q+c*z)>=0:continue
        a=0
        while z-a>1:
            i=(a+z)//2
            if h*Q*Q+i*(B*Q+c*i)<0:z=i
            else:a=i
        assert h*Q*Q+z*(B*Q+c*z)<0
        outside=z;go=(k,t,j)
    assert 0<inside<outside
    return (inside,gi,outside if outside<=U else None,go)

def boundary(guards,side,z):
    # Optional, stronger check of a unique transversal guard zero.
    if z is None:return None
    weak=[]
    for l,h,sl,sr,c,k,t,j in guards:
        b,B=(sl,sr) if side>0 else (-sr,-sl)
        if l*Q*Q+z*(b*Q-c*z)<=0:
            weak.append((k,t,j,B*Q+5*c*z<0,h*Q*Q+z*(B*Q+c*z)<0))
    if len(weak)!=1 or weak[0][-2:]!=(True,True):return None
    k,t,j=weak[0][:3]
    return (k,t,j,'closed' if t<j else 'open')

def audit(n,q,e4,qhi=None,stop=None,voltage=False):
    guards,k,count,ms=forced(n,q,e4,qhi,stop,voltage)
    pos=bracket(guards,1);neg=bracket(guards,-1)
    L=F(e4*Q,10000*(Q+pos[0]));H=F(e4*Q,10000*(Q-neg[0]))
    print('n q ell*10000',n,q,e4,'k',k,'current window',count,'comparisons',len(guards))
    print('theta positive',pos,'negative',neg)
    print('transversal boundaries',boundary(guards,1,pos[2]),boundary(guards,-1,neg[2]))
    print('ell interior closed bounds',L,H,'width (approx)',float(H-L))
    print('inward rounded ell at 1e-14',ceil(L.numerator*10**14,L.denominator),H.numerator*10**14//H.denominator)
    return pos,neg,L,H
if __name__=='__main__':
    if len(sys.argv)>1:audit(*map(int,sys.argv[1:]))
    else:
        audit(55,6288,12900)
        audit(80,6811,12920)
        audit(90,7054,12978)
        audit(90,7052,12978,7059)
        audit(90,7054,7318,7054,2921,True)
