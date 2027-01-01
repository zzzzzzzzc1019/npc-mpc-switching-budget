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
    def reciprocal(self):
        assert self.l*self.h>0
        return I(1/self.h,1/self.l)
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

a=F(13779,13780); b=F(1,2756)
U0=F(9000,1378)
# y20_c = a*c + ca, P s20 = (2/3,-4/3,2/3)
ca=g[0][2]/1378-U0*F(2,3)-g[1][2]/100
cc=-(ca+U0/3)/(a+b/264)
d=cc/88
U=U0+b*d
y=a*cc+ca
s20=C[20];s19=C[19]
i=[(U*F(1,6)-g[0][l]/1378+U0*F(3*s20[l]-1,3)+g[1][l]/100)/a for l in range(2)]+[cc]
print('id',s19,s20,'i=',i,'sumi=',sum(i),'d=',d,'U=',U,'y=',y)
# A19 = 2Uy+(2/3)U^2. g19=A19+v(c^2/44^2-2dc/44).
G_c=2*U*a+v*(2*cc/(44**2)-2*d/44)
G_d=2*b*y+F(4,3)*b*U-v*2*cc/44
q=G_d*G_c.reciprocal()
# c=cc+q t, d=d0-t; split other currents equally
g2=-2*b*a*q+F(2,3)*b*b+v*(q*q/(44*44)+2*q/44)
X1=2*U*a*q-2*b*y-F(4,3)*b*U
X2=-2*b*a*q+F(2,3)*b*b
print('grads',G_c,G_d,'q',q,'g2',g2,'X1',X1,'X2',X2)
assert g2.l>0 and X1.l>0
for dx in [I(0),I(0,F('.1')),I(F('.10')),I(0,F('.5')),I(0,F('1'))]:
    z=([x-q*dx/2 for x in i[:2]]+[cc+q*dx],d-dx)
    f=options(z,19,0)
    sep=min((f[j][1]-f[r][1]).l for j in f if j not in (19,20)for r in (19,20))
    if dx.h<=F('0.1'):assert sep>0
    print('test range',dx,'gapother',float(sep),'d',f[19][0][1],f[20][0][1], 'X',f[19][2],f[20][2])
print('ratio',float(X1.l)/math.sqrt(float(g2.h)),float(X2.h/g2.l),'width.1',float(g2.l)*.01)
