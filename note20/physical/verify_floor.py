"""Rational post-processing only. See recompute.py to regenerate block inputs."""
if not __debug__: raise RuntimeError('Enable assertions')
from fractions import Fraction as T
import math
z=T(9000,1378);a=T(1,13780);b2=T(2,3*2756**2);π=T(31416,10000)
assert z*z*T(8,3) < T(1067,100)**2
assert T(9990,1378)+T(3,4)*T(315,1000)<T(749,100)
assert T(1067*749,10000)<80
def verify(price='0.08',B=1777,req='1.4416',bound='0.75',const=17):
   target=T(req)
   v,p,t=T('0.70'),T('0.75'),T(bound)
   w=(470,55,const,1);s=[5,25,50]
   q0=[T(j,1000)for j in (173296,233163,242860)]
   q1=[T(j,1000)for j in (173303,233156,394100 if price!='0'else 242926)]
   q1[2]-=T(price)*B
   def ep(q):
       return [T(2,3)*z*z*j/2000-T(1,20000)for j in q]
   X=ep(q0);Y=ep(q1)
   def evaluate(e):
      vals=[]
      for i,h in enumerate(s):
         var=T(h*h-1,12)
         loss=(e-v)*(p-e)*T(315,1000)**2*var+80*var*(π/3000)**2/4
         low=((p-e)*X[i]+(e-v)*Y[i])/(p-v)-loss
         vals.append((low,b2*64*var))
      L=sum((1-T(1,w[i]))*(vals[i][0]-(vals[i-1][0]if i else 0))-(w[i]-1)*(vals[i][1]-(vals[i-1][1]if i else 0)) for i in range(3))
      G=e*(e-a)+(T('15.92')*a)**2
      return L-3*G*target*target,L/(3*G)
   y0,z0=evaluate(v);ym,_=evaluate((v+t)/2);y1,z1=evaluate(t)
   # quadratic Bernstein control coefficients
   mid=2*ym-(y0+y1)/2
   print(B,req,bound,'Bernstein',float(y0),float(mid),float(y1),'B_end',math.sqrt(z1))
   assert min(y0,mid,y1)>0
verify()
verify(B=1784,req='1.44')
verify(price='0',B=0,req='1.4409',bound='.736',const=21)

from fractions import Fraction as F
import math
a=F(1,13780);b2=F(2,3*2756**2); C0=F(2,3)*F(9000,1378)**2
H=(5,25,50);p=(470,55,17,1)
ksq=F(1592,100)**2
assert F(1592,100)*2*(F(31415926,10**9)-F(31415926,10**9)**3/6)>1

def floor(q,e,p=(470,55,17,1),B=1777,D=8):
    v=[F(s,10**12)for s in q];v[-1]-=F(8,100)*B
    T=F(0)
    for i,h in enumerate(H):
        n=F(h*h-1,12)
        T+=(F(1,p[i+1])-F(1,p[i]))*(C0*v[i]/2000-F(5,100000))-(p[i]-p[i+1])*n*b2*D**2
    g=e*(e-a)+ksq*a*a
    return T/(3*g)
z=floor((173352493901086,235182267753000,395782693005122),F(1))
m=math.isqrt((z.numerator*10**20)//z.denominator)

assert m==10855567322
print('nominal floor',m/1e10,'max difference at .1',1.435413104-m/1e10)
