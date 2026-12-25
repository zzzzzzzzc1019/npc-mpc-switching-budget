"""Critical points of the two-center problem, sorted insertion with segment tree.
Tree node = earliest forced symbol, latest one, number of changes, least cross distance.
"""
from math import inf
from itertools import groupby
from frontier import root,R,D
from binary import two_from_endpoints
import csv
def merge(a,b):
    if not a:return b
    if not b:return a
    x,y,k,p=a;u,v,m,q=b
    different=y[1]!=u[1]
    return x,v,k+m+int(different),min(p,q,u[0]-y[0] if different else inf)
def steps(l,u):
    M=max(l);m=min(u);n=len(l)
    E=sorted((max(0,d),i,s) for i in range(n) for s,d in enumerate((u[i]-M,m-l[i])))
    width=1<<(n-1).bit_length()
    T=[None]*(2*width);last=None
    if E[0][0]>0:
        yield 0,0,inf,[]
        last=0,inf
    for z,g in groupby(E,lambda v:v[0]):
        events=[];ok=True
        for v,i,s in g:
            events.append((i,s));p=width+i
            if T[p]:
                ok=False;break
            T[p]=((i,s),(i,s),0,inf)
            while p>1:
                p//=2;T[p]=merge(T[p*2],T[p*2+1])
        if not ok:
            yield z,inf,-1,events
            break
        _,_,k,b=T[1]
        j=inf if b==inf else (b-1)//2
        if (k,j)!=last:yield z,k,j,events
        last=k,j
def data():
    vals=[]
    for side in (1,0):
        l=[r[side] for r in R.values()];u=[r[3-side] for r in R.values()]
        pts=list(steps(l,u))
        for z,k,j,g in pts:
            assert two_from_endpoints([a+z for a in l],u)[:2]==(k,j)
        vals.append(pts)
    a,b=vals
    assert len(a)==len(b)
    out=[]
    for (lo,k,j,ev),(hi,m,t,eg) in zip(a,b):
        assert (k,j,ev)==(m,t,eg) and 0<=hi-lo<=2
        out.append((lo/(2*D),hi/(2*D),k,j,' '.join(str(i+30)+('H' if s else 'L') for i,s in ev)))
    assert all(x[1]<y[0] for x,y in zip(out,out[1:]))
    with (root/'critical.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['rLow','rHigh','minUpdates','Jmax','activated']);w.writerows(out)
    print('initial + changes including terminal',len(out),'last finite',out[-2],'terminal',out[-1])
def sharp():
    cnt=0
    for n in range(1,121):
        for j in range(16):
            g=2*j+1;p=(n-1)//g
            if p==0:l=[0]*n;u=[2]*n
            else:
                m=2*p+4;M=m-2
                l=[0]*n;u=[2*m]*n;u[0]=m
                for v in range(1,p+1):
                    if v%2:l[v*g]=m-2*v
                    else:u[v*g]=M+2*v
            got=[(w,h if j<=J else inf) for w,h,J,e in steps(l,u)]
            assert got==[(2*i,i) for i in range(p+1)]+[(m if p else 2,inf)],(n,j,got)
            cnt+=1
    print('attainment family',cnt,'PASS')
if __name__=='__main__':data();sharp()
