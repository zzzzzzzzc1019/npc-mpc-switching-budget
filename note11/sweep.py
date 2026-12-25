"""Reduced closed-loop experiment. Python >=3.10. Only dependency: ../note6.
python -B sweep.py 0 2000 > loop.csv   # inclusive endpoints, v=2/5
Each line can also be checked separately. Do not use -O.
"""
from pathlib import Path
import sys
from fractions import Fraction
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from note6.verify import S,read,opts,step,rotate,add,diff,scale,times,total
assert __debug__
N=2000
B=1777
U=10000*S//100000  # q=1 means w=10^-5
assert U*100000==10000*S
vnum,vden=2,5
HEADER='q,M,peak_lo_nV,peak_hi_nV,mse_lo_1e12,mse_hi_1e12,L,R,qnext,first_diff,freeze_prev,freeze_at'
@lru_cache(None)
def source():
    _,_,_,e,r,_,_,_=read()
    out=[]
    for k in range(30,4000):
        ne=rotate(e)
        r=rotate(r)
        out.append((e,ne,rotate(r)))
        e=ne
    return out

def codes(low,high):
    a,b,c,d=low
    A,B,C,D=high
    g0=max(6*(a-B),3*(a-C),2*(a-D))
    h0=max(6*(A-b),3*(A-c),2*(A-d))
    g1=min(max(3*(a-C),2*(a-D)),max(6*(b-C),3*(b-D)))
    h1=min(max(3*(A-c),2*(A-d)),max(6*(B-c),3*(B-d)))
    g2=min(2*(a-D),3*(b-D),6*(c-D))
    h2=min(2*(A-d),3*(B-d),6*(C-d))
    lo=tuple(max(0,(x+U-1)//U) for x in (g0,g1,g2))
    hi=tuple(max(0,x//U+1) for x in (h0,h1,h2))
    assert lo[0]>=lo[1]>=lo[2] and hi[0]>=hi[1]>=hi[2]
    assert all(a<=b for a,b in zip(lo,hi))
    return lo,hi

def peak(ms):
    M=z=sum(ms[:N])
    for k in range(N,2*N):
        z+=ms[k]-ms[k-N]
        if z>M:M=z
    return M

def invert(rows,old):
    def test(q):
        return peak(old+[(x>q)+(y>q)+(z>q) for x,y,z in rows])
    # Selection by counting ranks. No policy executions in this loop.
    l,h=-1,max(u[0] for u in rows)
    while h-l>1:
        m=(l+h)//2
        if test(m)>B:l=m
        else:h=m
    b=test(h)
    a=test(l) if l>=0 else -1
    assert b<=B and (l<0 or a>B)
    return h,a,b

def trial(q):
    i,d,s,_,_,V,old,p=read()
    ms=old.copy()
    y=step(i,d,s,source()[0][0],V)[1]
    pl=max(p,max(y[0],-y[1]))
    ph=max(p,max(y[1],-y[0]))
    mse=(0,0)
    rows=[];outer=[]
    L,R=0,None
    for k,(e,ne,ref) in enumerate(source(),30):
        u,h=step(i,d,s,e,V)
        G=[]
        low=[10**60]*4
        high=low.copy()
        for t,m in opts[s]:
            pred,z=step(u,h,t,ne,V)
            err=[diff(a,b) for a,b in zip(pred,ref)]
            se=total(times(a,a) for a in err)
            a,b=add(se,scale(times(z,z),vnum,vden))
            low[m]=min(low[m],a)
            high[m]=min(high[m],b)
            G.append((6*a+m*q*U,6*b+m*q*U,t,m,z,se))
        _,upper,t,m,z,se=min(G)
        assert all(upper<r[0] for r in G if r[2]!=t),(k,q)
        assert max(high)<10**60
        cut,up=codes(low,high)
        if cut!=up:
            # All three common-mode states give the same unpenalised cost
            # on the exactly zero-sum model. Resolve an isolated zero tie.
            ceiling=min(b-n*q*U for a,b,j,n,_,_ in G)
            tied=sorted((j,n) for a,b,j,n,_,_ in G if a-n*q*U<=ceiling)
            if all(j in (0,13,26) for j,n in tied) and all(
                    l==h or (l,h)==(0,1) for l,h in zip(cut,up)):
                zero_m=tied[0][1]
                cut=up=tuple(l if l==h else int(zero_m>i)
                             for i,(l,h) in enumerate(zip(cut,up)))
                assert sum(t>0 for t in cut)==zero_m
                print('zero tie',q,k,s,tied,'cuts',cut,file=sys.stderr)
        assert m==sum(x>q for x in cut)==sum(x>q for x in up)
        rows.append(cut)
        outer.append(up)
        if m<3:L=max(L,cut[m])
        if m>0:R=cut[m-1]-1 if R is None else min(R,cut[m-1]-1)
        ms.append(m)
        pl=max(pl,z[0],-z[1])
        ph=max(ph,z[1],-z[0])
        if k>=2000:mse=add(mse,se)
        i,d,s=u,h,t
    assert L<=q and (R is None or R>=q)
    nxt,a,b=invert(rows,old)
    first=next((k for k,c in enumerate(rows,30) if sum(x>nxt for x in c)!=ms[k]),-1)
    if rows!=outer:
        # A tie far from q and the two proposal tests need not be resolved.
        # Bound both cut arrays and require ALL quantities used below to agree.
        assert (nxt,a,b)==invert(outer,old)
        for y in (nxt,nxt-1):
            assert all(sum(t>y for t in lo)==sum(t>y for t in hi)
                       for lo,hi in zip(rows,outer))
        assert L==max([0]+[c[m] for m,c in zip(ms[30:],outer) if m<3])
        assert R==min((c[m-1]-1 for m,c in zip(ms[30:],outer) if m>0),default=None)
    M=peak(ms)
    assert (M<=B)==(nxt<=L)
    assert (first<0)==(L<=nxt and (R is None or nxt<=R))
    assert (first<0)==(nxt==L)
    assert M<=B or (R is not None and nxt>R)
    punit=S//10**9
    sunit=S*6000//10**12
    return q,M,pl//punit,-(-ph//punit),mse[0]//sunit,-(-mse[1]//sunit),L,R if R is not None else 'inf',nxt,first,a,b

if __name__=='__main__':
    a,b=map(int,sys.argv[1:3])
    if len(sys.argv)>3:
        v=Fraction(sys.argv[3])
        vnum,vden=v.numerator,v.denominator
        assert v>0
    assert 0<=a<=b
    print(HEADER,flush=True)
    for q in range(a,b+1):
        print(*trial(q),sep=',',flush=True)
