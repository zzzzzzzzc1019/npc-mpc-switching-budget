"""Independent high-precision D2 evaluation of the short analytical examples.
Only the Fractions program and the mathematical inequalities give the proof.
Decimal arithmetic (including the diagnostic tie tolerance here) is illustrative.
"""
from decimal import Decimal as D, localcontext
from itertools import product
if not __debug__:raise RuntimeError("Keep assertions enabled.")
def add(u,v):return tuple(x+y for x,y in zip(u,v))
def mul(k,u):return tuple(k*x for x in u)
def sub(u,v):return add(u,mul(-1,v))
def proj(u):return sub(u,(sum(u)/3,)*3)
def norm(u):return sum(t*t for t in u)
def trig():
    def atan(x):
        y=x;z=x
        for k in range(1,130):
            y*=-x*x
            z+=y/(2*k+1)
        return z
    t=(16*atan(D(1)/5)-4*atan(D(1)/239))/1000
    a=D(1);b=t;c=a;s=b
    for j in range(1,40):
        a*=-t*t/(2*j*(2*j-1))
        b*=-t*t/(2*j*(2*j+1))
        c+=a;s+=b
    return c,s/D(3).sqrt()
def run():
    g=D(1)/1378;R=D('.1');a=1-R*g;v=D('.9')
    co,si=trig()
    def P(u):
        return tuple(co*u[j]+si*(u[(j-1)%3]-u[(j+1)%3]) for j in range(3))
    zero=(0,0,0)
    states=list(product((-1,0,1),repeat=3))
    def step(i,d,E,s,z):
        poles=proj(tuple((18000*j+abs(j)*d)/2 for j in s))
        return (add(i,mul(g*z,sub(sub(E,mul(R,i)),poles))),
                d-sum((u for u,j in zip(i,s) if j==0),D(0))/44)
    def experiment(e,I,d,h,center):
        rhs=sub(sub(I,mul(g/center,e)),mul(g/a,P(e)))
        J=rhs
        for _ in range(36):
            J=mul(1/a,sub(rhs,mul(R*g,P(J))))
        em=add(mul(1/a,e),mul(R,J))
        e0=P(em);e1=P(e0)
        ref=add(add(mul(a,I),mul(g,e1)),h)
        def trial(ell,q,tie=False):
            z=1/ell
            i0,d0=step(J,d,em,zero,z)
            ip,dp=step(i0,d0,e0,zero,D(1))
            scores=[]
            for j,s in enumerate(states):
                i2,d2=step(ip,dp,e1,s,D(1))
                m=sum(map(abs,s))
                score=(norm(sub(ref,i2))+v*d2**2)/10000+D(m*q)/6000000
                scores.append(score)
            smallest=min(scores)
            winners=[j for j,c in enumerate(scores) if c-smallest<D('1e-80')]
            assert (len(winners)>1)==tie,(ell,q,winners)
            ix=min(winners)
            ix1,dx1=step(i0,d0,e0,zero,z)
            ix2,dx2=step(ix1,dx1,e1,states[ix],z)
            return ix,dx2,norm(sub(ref,ix2))/3,winners
        return trial
    e=tuple(map(D,(2000,5800,-7800)));I=(D('8.8'),D(0),D('-8.8'))
    d=D('7.9');c=D(3000001)/3000000;delta=D('1e-6')
    def coeff(scale,Ij):
        p=g*scale
        return (p**2*2/3+v*((d+Ij/44)**2-d*d)+D(7054)/600)/(2*p)
    x0=coeff((18000-d)/2,I[0])
    x2=-coeff((18000+d)/2,I[2])
    def pocket(mu):
        x=x0+mu/(g*(18000-d))
        return experiment(e,I,d,(x,-x-x2,x2),c)
    f=pocket(D(0))
    tie=f(c,7054,True)
    assert tie[3]==[4,13,14] and D('8.099')<tie[1]<D('8.1')
    assert f(c,7055)[0]==13
    print('tie, true voltage',tie[3],format(tie[1],'.17f'))
    for n in (0,1,5,10,20,40,60):
        m=2**n;mu=delta/m
        left=1-delta+2*delta*((2*m)//3)/m
        right=left+2*delta/m
        assert left<c<right
        p=pocket(mu)
        for fn in (f,p):
            for ell,k in ((left,13),(right,14)):
                a1=fn(ell,7054);a2=fn(ell,7055)
                assert a1[0]==k and a2[0]==13 and abs(a1[1])<=8 and abs(a2[1])<=8
            assert fn(1-delta,7054)[2]<fn(1+delta,7055)[2]
        assert p(c,7054)[0]==4 and p(c,7054)[1]>8
        assert p(c,7055)[0]==13
        print('depth',n,'neighbor codes 13,14; interior 4 for mu',mu)
    u=(D(1),D('-.5'),D('-.5'));b=D('8164.97')*g
    w=6000*g
    xi=(D('1.5')*w*w+v*(b/44)**2+D(7054)/600)/(3*w)
    f=experiment(mul(D('8164.97'),u),mul(b,u),D(0),mul(xi,u),D(1))
    assert f(D(1),7054,True)[3]==[4,13]
    assert f(D(1),7055)[0]==13
    T=xi*xi/2
    last=D(0)
    for n in [6,12,24,48,64]:
        eps=D(10)**(-n)
        A=f(1/(1+eps),7054);B=f(1/(1-eps),7054)
        C=f(1/(1-eps),7055)
        assert A[0]==13 and B[0]==4 and C[0]==13
        assert last<A[2]<T<C[2] and B[2]<T
        last=A[2]
    print('unattained MSE',format(T,'.15f'),'value at root',format(f(D(1),7054,True)[2],'.15f'))
if __name__=='__main__':
    with localcontext() as ctx:
        ctx.prec=110
        run()
