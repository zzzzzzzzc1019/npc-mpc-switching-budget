"""Independent trajectory and grid inverse checker.
Uses a common error radius and raw comparisons. No call to sweep.py/note6 code.
The model initial snapshot is the sole shared input. No floating point decisions.
"""
import json,sys
from math import isqrt,factorial
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from functools import lru_cache
if not __debug__:raise RuntimeError('assertions required')
root=Path(__file__).resolve().parent
D=10**70
def fixed(x):return x.numerator*D//x.denominator
def coeffs():
    # Machin arctangent series through 60 terms, positive first omitted term.
    def atan(n):
        y=sum(F((-1)**k,(2*k+1)*n**(2*k+1)) for k in range(60))
        return y,y+F(1,121*n**121)
    a,b=atan(5);h,j=atan(239)
    lo,hi=(16*a-4*j)/1000,(16*b-4*h)/1000
    assert 0<lo<hi<F(1,100)
    # Shorten rational denominators prior to evaluation.
    lo=F(fixed(lo),D);hi=F(1+fixed(hi),D)
    def poly(x,n,t):
        return sum((-1)**k*x**(2*k+t)/factorial(2*k+t) for k in range(n))
    z=isqrt(3*D*D)
    c=fixed(poly(hi,18,0))
    s=fixed(poly(lo,18,1)*D/(z+1))
    assert poly(lo,19,0)*D<=c+2 and poly(hi,19,1)*D*D/z<=s+2
    assert 0<c<D and 0<s<D//500
    return c,s
C,S=coeffs()
def rise(b):return (101*b+99)//100+10**6
def rotate(e):
    assert max(map(abs,e))<10**5*D
    return tuple((x*C+(e[j-1]-e[(j+1)%3])*S)//D for j,x in enumerate(e))
def seed():
    data=json.loads((root.parent/'note6'/'seed.json').read_text())
    def real(x):return F(float.fromhex(x))
    def centered(key):
        a=list(map(real,data[key]))
        return tuple(fixed(x-sum(a)/3) for x in a)
    u,d=map(real,[data['upper'],data['lower']])
    return (centered('iabc'),fixed(u-d),data['old'],centered('D2_eabc'),
            centered('iref'),fixed(u+d),data['on'],F(data['peak_prior']))
X,H,A,E,I,V,ON,P=seed()
states=list(product((-1,0,1),repeat=3))
def gate(a):
    return [(int(j==1),int(j>=0),int(j<=0),int(j==-1)) for j in a]
def count(a,b):
    return sum(s<t for x,y in zip(gate(a),gate(b)) for s,t in zip(x,y))
allow=[[(t,count(a,b)) for t,b in enumerate(states)
        if all(i*j!=-1 for i,j in zip(a,b))] for a in states]
def advance(x,h,a,e):
    p=[V*j+h*abs(j) for j in states[a]]
    z=sum(p)
    r=tuple(i+(30*y-3*i-5*(3*b-z))//41340 for i,y,b in zip(x,e,p))
    return r,h-sum(i for i,j in zip(x,states[a]) if not j)//44
@lru_cache(None)
def sources():
    e,i,b=E,I,1
    out=[]
    for _ in range(3970):
        y=rotate(e);i=rotate(i);b=rise(b)
        out.append((e,y,rotate(i),rise(b)))
        e=y
    return out

def peak(ms):
    prefix=[0]
    for m in ms:prefix.append(prefix[-1]+m)
    return max(x-y for x,y in zip(prefix[2000:],prefix))
def win(row,price,tol):
    # Unnormalised scores 30*D^2*10000*J and absolute errors in those units.
    a,m,t=min((x+j*price,j,k) for x,j,k in row)
    gap=min(x+j*price-a for x,j,k in row if k!=t)
    assert gap>2*tol
    return m,t,gap-2*tol
def evaluate(q,scale,v=F(2,5),*,proposal=None):
    assert D%scale==0
    assert 0<v<=F(3,2)
    jv,den=v.numerator,v.denominator
    unit=den*D*D*10000//scale
    x,h,a=X,H,A
    low=high=fixed(P)
    y=advance(x,h,a,E)[1]
    low=max(low,abs(y)-10*rise(1))
    high=max(high,abs(y)+10*rise(1))
    hist=ON.copy();rows=[]
    se=se_error=0
    gap=10**200
    for e,ne,r,b in sources():
        x,h=advance(x,h,a,e)
        row=[];dv={};sq={}
        for t,m in allow[a]:
            i,d=advance(x,h,t,ne)
            dif=[s-z for s,z in zip(i,r)]
            assert max(map(abs,dif+[d]))<10**5*D and 10*b<D
            sq[t]=sum(z*z for z in dif)
            score=den*sq[t]+jv*d*d
            row.append((6*score,m,t))
            dv[t]=d
        err=6*den*5*10**6*b*D
        m,a,g=win(row,q*unit,err)
        gap=min(gap,g)
        if len(hist)>=2000:
            se+=sq[a]
            se_error+=5*10**6*b*D
        hist.append(m)
        low=max(low,abs(dv[a])-10*b)
        high=max(high,abs(dv[a])+10*b)
        # For a frozen counterfactual only m matters. Use all commands to find
        # the group minima. The runner-up bound at qnext is cross-group.
        group=tuple(min(score for score,j,t in row if j==z) for z in range(4))
        rows.append((group,err))
    def test(k,strict):
        p=k*unit; h=ON.copy()
        for (a,b,c,d),err in rows:
            z=(a,b+p,c+2*p,d+3*p)
            v=min(z);m=z.index(v)
            if strict:assert all(t>v+2*err for j,t in enumerate(z) if j!=m)
            h.append(m)
        return peak(h),h
    # The search only proposes a boundary. The two neighbours below certify it.
    l,r=(-1,scale) if proposal is None else (proposal-1,proposal)
    while r-l>1:
        mid=(l+r)//2
        if test(mid,False)[0]<=1777:r=mid
        else:l=mid
    assert l>=0
    before=test(l,True)[0];after,alt=test(r,True)
    assert before>1777>=after
    first=next((k for k,(a,b) in enumerate(zip(hist,alt)) if a!=b),-1)
    out=peak(hist),r,before,after,first,low*10**9//D,(high*10**9+D-1)//D
    if proposal is not None:
        u=D*D*6000//10**12
        return out+((se-se_error)//u,-(-(se+se_error)//u))
    return out+(gap*10**15//(den*D*D*10000*3),)
def orbit(scale,limit=128,v=F(2,5),start=F(1,200)):
    q=int(start*scale)
    seen={}
    print('scale,q,M,qnext,frozen_prev,frozen_at,first_diff,dlo_nV,dhi_nV,radius_femto',flush=True)
    for j in range(limit):
        if q in seen:
            print('repeat',q,'length',j-seen[q],flush=True)
            return
        seen[q]=j
        a=evaluate(q,scale,v)
        print(scale,q,*a,sep=',',flush=True)
        q=a[1]
    print('unresolved',limit)
if __name__=='__main__':
    for t in (sys.argv[1:] or ['100000']):orbit(int(t))
