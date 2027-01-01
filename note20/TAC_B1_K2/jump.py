if not __debug__: raise RuntimeError("Enable assertions")
import math,numpy as np,time
from itertools import product
from fractions import Fraction as F
A=10**33
def arc(m):
    p=sum((F((-1)**i,(2*i+1)*m**(2*i+1)) for i in range(33)),F())
    return p - F(1,67*m**67),p
x,y=arc(5);u,v=arc(239)
pii=3141592653589793238462643383279502
assert F(pii,A)<16*x-4*v<16*y-4*u<F(pii+1,A)
mag=math.isqrt(200000000*A*A//3)
def cosine(j):
    j=min(j%6000,(-j)%6000)
    if j>1500:return -cosine(3000-j)
    z=j*pii//3000
    c=A
    for i in range(21,0,-1):c=A-c*z*z//((2*i-1)*2*i*A*A)
    return mag*c//A
assert F(1571,1000)**44/F(math.factorial(44))<1/A
# max angle error 1.5/A, rounded nested terms <= cosh(1.571)/A < 3/A, Taylor <1/A
Zg=[tuple(cosine(3*t+j)for j in (0,-2000,2000)) for t in range(2000)]
assert all(tuple(-q for q in Zg[t])==Zg[t+1000] for t in range(1000))

from itertools import product
class I:
    def __init__(self,a,b=None):
        self.l=F(a);self.h=self.l if b is None else F(b)
    def __add__(self,x):
        if not isinstance(x,I):x=I(x)
        return I(self.l+x.l,self.h+x.h)
    __radd__=__add__
    def __neg__(self):return I(-self.h,-self.l)
    def __sub__(self,x):return self+-x
    def __rsub__(self,x):return x+-self
    def __mul__(self,x):
        if not isinstance(x,I):x=I(x)
        p=[self.l*x.l,self.h*x.l,self.l*x.h,self.h*x.h]
        return I(min(p),max(p))
    __rmul__=__mul__
    def __truediv__(self,x):return self*F(1,x)
    def __repr__(self):return str([float(self.l),float(self.h)])
g=[[I(F(x-100000,A),F(x+100000,A))for x in e]for e in Zg[:4]]
C=list(product((-1,0,1),repeat=3))
def at(z,t=0):
   return ([g[t][0]/100,g[t][1]/100+z,g[t][2]/100-z],I(0))
v=F(829516,10**6)
def one(st,s,t):
    i,d=st;u=[S*9000+d*F(abs(S),2)for S in C[s]]
    q=[b+(e-b/10-k+sum(u)/3)/1378 for e,b,k in zip(g[t],i,u)]
    d1=d-sum((a for a,b in zip(i,C[s])if b==0),I(0))/44
    x=[a-b/100 for a,b in zip(q,g[t+1])]
    err=sum(k*k for k in x)
    return (q,d1),err+v*d1*d1,err
def options(st,m,t):
    return {a:one(st,a,t)for a,b in enumerate(C)if all(abs(i-j)<2 for i,j in zip(C[m],b))}
def out(x,pr=True):
    first=options(at(x),20,0)
    gap=first[20][1]-first[19][1]
    minimum=min((first[s][1]-first[h][1]).l for s in first if s not in (19,20)for h in (19,20))
    if pr:print('gap',gap,'next',float(minimum))
    assert minimum>20
    val=[]
    for i,j in [(20,22),(19,19)]:
        st,_,a=first[i]
        p=options(st,i,1)
        g2=min((p[k][1]-p[j][1]).l for k in p if k!=j)
        assert g2>2
        ev=a+p[j][2];val.append(ev)
        if pr:print(i,j,ev,float(g2),st[1],p[j][0][1])
    return gap,val[0]-val[1]
xlo=F('-4.872734');xhi=F('-4.872733')
r=out(I(xlo,xhi));assert r[1].l>13 and out(I(xlo),False)[0].h<0<out(I(xhi),False)[0].l
print('jump',r[1])
print('edge',out(I(xlo),False),out(I(xhi),False))
def sing(x):
    old=at(I(x))
    a,f0,c0=one(old,20,0)
    b,g0,d0=one(old,19,0)
    _,_,c1=one(a,22,1);_,_,d1=one(b,19,1)
    return f0-g0,c0+c1-d0-d1
# exact derivative of each quadratic using midpoint difference
for t in (xlo,xhi):
    print('derivative',[(a-b)/2 for a,b in zip(sing(t+1),sing(t-1))])
lo=xlo;hi=xhi
for j in range(51):
    mid=(lo+hi)/2;xx=sing(mid)[0]
    if xx.l>0:hi=mid
    elif xx.h<0:lo=mid
    else:break
print('root w/ jump',float(lo),float(hi),out(I(lo,hi),False))
