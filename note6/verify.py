"""Independent endpoint check. Python 3.10+, no external libraries, no input other than seed.json."""
from fractions import Fraction as F
from itertools import product
from math import factorial as fac, isqrt
from pathlib import Path
import json, sys
if not __debug__:
    raise RuntimeError('Assertions required. Do not run with -O.')
S = 10**36
def enclose(q):
    q = F(q)*S
    return q.numerator//q.denominator, -((-q.numerator)//q.denominator)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def diff(a,b):return a[0]-b[1],a[1]-b[0]
def scale(a,p,q=1):
    l,r=a if p>=0 else a[::-1]
    return l*p//q,-((-r*p)//q)
def times(a,b):
    vals=[i*j for i in a for j in b]
    return min(vals)//S,-((-max(vals))//S)
def total(a):
    a=list(a)
    return sum(x for x,y in a),sum(y for x,y in a)
def mag(a):return max(-a[0],a[1])
def trig():
    # Machin identity. Alternating series, bounds before any Taylor evaluations.
    def atan(n):
        q=sum(F((-1)**k,(2*k+1)*n**(2*k+1)) for k in range(36))
        return q,q+F(1,73*n**73)
    a,b=atan(5);c,d=atan(239)
    l=(16*a-4*d)/1000;u=(16*b-4*c)/1000
    assert 0<l<u<F(1,100)
    def T(x,n,o):return sum((-1)**k*x**(2*k+o)/fac(2*k+o) for k in range(n))
    cs=enclose(T(u,10,0))[0],enclose(T(l,11,0))[1]
    sn=enclose(T(l,10,1))[0],enclose(T(u,11,1))[1]
    s=isqrt(3*S*S)
    return cs,times(sn,(enclose(F(S,s+1))[0],enclose(F(S,s))[1]))
cosine,sine3=trig()
def rotate(a):
    return [add(times(x,cosine),times(diff(a[(j-1)%3],a[(j+1)%3]),sine3)) for j,x in enumerate(a)]
A=list(product((-1,0,1),repeat=3))
def gate(t):
    return sum(([(0,0,1,1),(0,1,1,0),(1,1,0,0)][p+1] for p in A[t]),())
def cost(s,t):
    return sum(x<y for x,y in zip(gate(s),gate(t)))
opts=[[(t,cost(s,t)) for t in range(27) if max(abs(x-y) for x,y in zip(A[s],A[t]))<=1] for s in range(27)]
def step(i,d,s,e,V,gain=None):
    U=scale(add(V,d),1,2);W=scale(diff(d,V),1,2)
    pole=[(W,(0,0),U)[k+1] for k in A[s]]
    mean=scale(total(pole),1,3)
    inc=[scale(diff(diff(g,scale(x,1,10)),diff(y,mean)),1,1378) for x,g,y in zip(i,e,pole)]
    new=[add(x,q if gain is None else times(q,gain)) for x,q in zip(i,inc)]
    delta=diff(d,scale(total(x for k,x in zip(A[s],i) if k==0),1,44))
    return new,delta
def read():
    z=json.loads(Path(__file__).with_name('seed.json').read_text(encoding='utf8'))
    def exact(a):return F(float.fromhex(a))
    def centered(k):
        raw=list(map(exact,z[k]))
        return [enclose(x-sum(raw)/3) for x in raw]
    u,l=map(exact,(z['upper'],z['lower']))
    assert len(z['on'])==30 and sum(z['on'])==23
    return centered('iabc'),enclose(u-l),z['old'],centered('D2_eabc'),centered('iref'),enclose(u+l),z['on'],enclose(F(z['peak_prior']))[1]
def verify(radius,noise,spread=F(0)):
    assert 0<=radius<=F('0.4') and noise>=0 and 0<=spread<1
    gain=(enclose(1/(1+spread))[0],enclose(1/(1-spread))[1])
    # Simultaneous enclosures for arbitrary per-decision v and additive errors in each unscaled score.
    low=F('0.001522')*10000*S;high=F('0.001524')*10000*S
    weight=(enclose(F('0.4')-radius)[0],enclose(F('0.4')+radius)[1])
    delta=enclose(noise)[1]
    i,d,s,e,r,V,ms,peak=read()
    peak=max(peak,mag(step(i,d,s,e,V)[1]))
    live=[(i,d,s,ms,peak,0,0,())];ends=[];forks=[];nodes=0
    for j in range(30,4000):
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        new=[]
        for i,d,s,ms,peak,rolling,worst,path in live:
            nodes+=1
            u,y=step(i,d,s,e,V)
            W={};base={}
            for t,m in opts[s]:
                pred,h=step(u,y,t,ne,V)
                err=[diff(a,b) for a,b in zip(pred,ref)]
                base[t]=total(times(a,a) for a in err),times(h,h)
                G=add(base[t][0],times(weight,base[t][1]))
                W[t]=(m,G[0]-delta,G[1]+delta,h)
            L=min(a[1] for a in W.values());U=min(a[2] for a in W.values())
            def winner(x):
                # Every exact choice is covered. Require a unique certified winner at each endpoint.
                possible=[(a[0],a[2],t) for t,a in W.items() if a[2]<=L+x]
                assert possible,('admission',j)
                m,score,t=min(possible)
                assert all(a[1]>U+x for a in W.values() if a[0]<m),('cheaper',j)
                assert all(score<a[1] for b,a in W.items() if a[0]==m and b!=t),('tie',j)
                return t
            a,b=winner(low),winner(high)
            if a!=b:
                assert W[a][0]==W[b][0]+1
                p=F(W[b][1]-U,10000*S);q=F(W[b][2]-L,10000*S)
                assert low<p*10000*S<=q*10000*S<high
                forks.append((j,a,b))
                print('fork',j,a,b,'threshold bounds',p,q,'previous 1999',sum(ms[-1999:]))
                if j==3288:
                    assert all(W[a][2]<W[t][1] for t in W if t!=a)
                    J=diff(base[b][0],base[a][0]);D=diff(base[b][1],base[a][1])
                    assert D[0]>0
                    print('positive slope',F(D[0],10000*S),F(D[1],10000*S))
                    for sign in (-1,1):
                        weights=enclose(F('0.4')+sign*radius)
                        ext=add(add(J,times(weights,D)),enclose(sign*2*noise))
                        print('endpoint',sign,F(ext[0],10000*S),F(ext[1],10000*S))
            for t in sorted({a,b}):
                m,_,_,h=W[t]
                label=path+((j,t),) if a!=b else path
                v=ms+[m]
                actual,_=step(i,d,s,e,V,gain)
                _,h=step(actual,y,t,ne,V)
                p=max(peak,mag(h))
                w=rolling+m-(ms[-2000] if j>=2000 else 0)
                if j==30:w+=sum(ms)
                worst2=max(worst,w) if j>=1999 else 0
                assert worst2<=1777
                if max(h[0],-h[1])>8*S:
                    assert j==3306 and label==((3288,7),)
                    assert max(h[0],-h[1])*100000>(836905 if not spread else 800000)*S
                    ends.append((label,False))
                    print('failed',label,'decision',j,'absolute d lower',F(max(h[0],-h[1]),S),'max completed window',worst2)
                else:
                    assert p*100000<(779938 if not spread else 800000)*S
                    if j==3999:
                        assert worst2==1574
                        ends.append((label,True))
                        print('passed',label,'peak upper',F(p,S),'max window',worst2)
                    else:new.append((actual,y,t,v,p,w,worst2,label))
        live=new;e=ne
    assert forks==[(3288,7,4),(3631,8,5)]
    assert len(ends)==3 and sum(ok for label,ok in ends)==2 and nodes==4356
    print('verified',nodes,'nodes, weight radius',radius,'score error',noise,'L radius',spread)
if __name__=='__main__':
    verify(F(sys.argv[1]) if len(sys.argv)>1 else F(0),F(sys.argv[2]) if len(sys.argv)>2 else F(0),F(sys.argv[3]) if len(sys.argv)>3 else F(0))
