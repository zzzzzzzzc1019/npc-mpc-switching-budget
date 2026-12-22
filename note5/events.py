"""Independent cell labelling on the full x and t partitions. Integer arithmetic only."""
from math import log
from fractions import Fraction as F
from pathlib import Path
import csv

def poly(q):
    p=[1]
    for _ in range(q):
        p=[sum(p[max(0,i-3):i+1]) for i in range(len(p)+3)]
    return p
def coeff(p,k):return p[k] if 0<=k<len(p) else 0
def formula(q,T):
    a=poly(q-1)
    return coeff(a,T-3)+coeff(a,T)
def runs(v):return (v & ~(v<<1)).bit_count()
def digits(a,q):
    return sum((a//4**j)%4 for j in range(q))
def check(q):
    # x cells divided into 2 halves. At sweep t=j/(2M) affect exactly the j lower halves.
    # First half includes left endpoint; rightmost half includes x=1, T>=1.
    M=4**q
    costs=[digits(M-1-i,q) for i in range(M)]
    checked=0
    for T in range(1,3*q):
        bitmaps=[]
        for b in [T-1,T]:
            bitmaps.append(int(''.join('11' if c<=b else '00' for c in reversed(costs)),2))
        before,after=bitmaps
        def value(j):
            mask=(1<<j)-1
            return runs((before & mask)|(after & ~mask))
        counts=[value(i) for i in range(2*M+1)]
        assert counts[0]==counts[1] and counts[-1]==counts[-2]
        events=[i for i in range(1,M) if len(set(counts[2*i-1:2*i+2]))>1]
        expected=sorted(i+(i%4==3) for i,w in enumerate(costs) if w==T and i%4 in (0,3))
        assert events==expected and len(events)==formula(q,T)
        checked+=1
    return checked
def word(x,t,n):
    lo=F(0); w=F(1); out=[]
    for k in range(1,n+1):
        if k>=4 and k&(k-1)==0:
            m=int(x<t)
        elif k>=5 and (k-1)&(k-2)==0:
            m=1-out[-1]
        else:
            w/=4
            m=sum(x<lo+j*w for j in (1,2,3))
            lo+=(3-m)*w
        out.append(m)
    return out
def autonomous(x,t,n):
    l=F(0);r=F(1);a=F(1,2);b=F(1,4);c=F(1,16);flag=None
    out=[]
    for k in range(n):
        if flag is not None:
            m=flag;flag=None
        elif 2*a<3*c:
            m=int(x<t)
            c=b
            flag=1-m
        else:
            v=[((4-i)*l+i*r)/4 for i in range(5)]
            m=sum(x<y for y in v[1:4])
            l,r=v[3-m:5-m]
        a/=2;b/=4
        out.append(m)
    return out
def direct(n):
    rho=F(1777,2000); p=n.bit_length()-3;q=n-1-2*p;M=4**q
    T=int(rho*n)-p
    checks=0
    for j in range(2*M+1):
        t=F(j,2*M)
        for i in sorted({0,M-1,*[min(M-1,max(0,j//2+s)) for s in (-2,-1,0,1,2)]}):
            for x in [F(i,M),F(2*i+1,2*M),F(1) if i==M-1 else F(4*i+3,4*M)]:
                v=word(x,t,n+1)
                assert autonomous(x,t,n+1)==v
                a=p+digits(M-1-i,q)
                assert (sum(v[:n-1]),sum(v[:n]),sum(v))==(a,a+(x<t),a+1)
                checks+=1
    return n,q,T,formula(q,T),checks
def rate():
    rho=1777/2000
    lo=0;hi=1
    for _ in range(80):
        z=(lo+hi)/2
        p=sum(z**j for j in range(4))
        if sum(j*z**j for j in range(4))<rho*p:lo=z
        else:hi=z
    return z,log(p)-rho*log(z)
if __name__=='__main__':
    assert __debug__
    print('exhaustive (q,T) cases',sum(check(q) for q in range(1,7)))
    for n in [4,8]:print('direct n q T count tests',*direct(n))
    for i in range(9):
        for j in range(5):
            x,t=F(i,8),F(j,4)
            assert autonomous(x,t,513)==word(x,t,513)
    print('autonomous rational checks through 513: 45')
    print('z, entropy',rate())
    with Path(__file__).with_name('events.csv').open('w',newline='') as out:
        wr=csv.writer(out);wr.writerow(['n','q','T','born','log_rate'])
        for j in range(2,11):
            n=2**j;p=j-2;q=n-1-2*p;T=1777*n//2000-p
            k=formula(q,T)
            wr.writerow([n,q,T,k,log(k)/n])
            print(n,q,T,k if n<=64 else len(str(k)),log(k)/n)
