"""Direct 1D verification, independent from Common.cs.
Exact affine costs for fixed w=q/10^6 on continuous v in [0,V].
Each interval is lo,hi,closed-left,closed-right. Ties go to the smaller action ID."""
import sys,json,time
from fractions import Fraction as F
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent/'m2_datafree_r1'))
import cold as c
if not __debug__:raise RuntimeError()
def nonempty(lo,hi,x,y):
    return lo<hi or (lo==hi and x and y)
def meet(i,j):
    a,b,x,y=i;f,g,u,v=j
    l,h=max(a,f),min(b,g)
    cl=(a!=l or x) and (f!=l or u)
    ch=(b!=h or y) and (g!=h or v)
    if nonempty(l,h,cl,ch):return (l,h,cl,ch)
def squash(seq):
    res=[]
    for a,b,x,y in sorted(seq,key=lambda z:(z[0],not z[2],z[1])):
        if not res:res.append((a,b,x,y));continue
        l,r,u,v=res[-1]
        if a>r or (a==r and not x and not v):res.append((a,b,x,y));continue
        if b>r:res[-1]=l,b,u,y
        elif b==r:res[-1]=l,b,u,y or v
    return res
def common(s,t):
    return squash(z for a in s for b in t if (z:=meet(a,b)))
def winners(tab,q,I):
    # Multiply by 600, since kappa*w=q/600. All actions share the state denominator.
    score=[(600*ec+q*mc,600*vc,j) for j,(ec,vc,mc) in tab.items()]
    L,H,cl,ch=I
    opt=min(score,key=lambda row:(row[0]*L.denominator+row[1]*L.numerator,row[2]))
    # A competitor beaten strictly at both endpoints cannot win in the interior.
    keep=[]
    for a,b,s in score:
        if (a-opt[0])*L.denominator+(b-opt[1])*L.numerator>0 and (a-opt[0])*H.denominator+(b-opt[1])*H.numerator>0:continue
        keep.append((a,b,s))
    for a,b,s in keep:
        l,h,x,y=I
        for g,k,t in keep:
            # (g-a)+(k-b)*v >=0, strict if t<s
            slope=k-b;bias=g-a
            if slope==0:
                if bias<0 or (bias==0 and t<s):break
            elif slope>0:
                u=bias*l.denominator+slope*l.numerator
                if u<0:l,x=F(-bias,slope),t>s
                elif u==0 and t<s:x=False
            else:
                u=bias*h.denominator+slope*h.numerator
                if u<0:h,y=F(-bias,slope),t>s
                elif u==0 and t<s:y=False
            if not nonempty(l,h,x,y):break
        else: yield s,(l,h,x,y)
def spans(horizon,plant,q,V):
    live=[((F(0),F(V),True,True),c.start(0),22)]
    out={}
    for k in range(horizon):
        tmp=[]
        for I,x,old in live:
            y=c.run_step(x,old,k,plant)
            for s,box in winners(c.predict(x,old,k),q,I):
                _,z,t=c.run_step(y,s,k+1,plant)
                if abs(z)<=8*t:tmp.append((box,y,s))
        live=tmp
        out[k+1]=squash([p for p,y,s in live])
    return out
def serialize(seq):
    return [dict(lo=float(a),hi=float(b),closed_lo=x,closed_hi=y,lo_frac=str(a),hi_frac=str(b)) for a,b,x,y in seq]
def run(q,n,V):
    start=time.perf_counter()
    A,B,C=[spans(n,p,q,V) for p in (7,10,13)]
    results={};last=None
    for h in range(1,n+1):
        u=common(common(A[h],B[h]),C[h])
        if h>1:assert common(u,last)==u
        if last!=u or h in (12,20,26,40,60,80,96,110,138,n):
            results[h]={'all':serialize(u),'07':serialize(A[h]),'10':serialize(B[h]),'13':serialize(C[h])}
        last=u
    for h in [26,40,n]:
        if h in results:print(q,h,[(j['lo'],j['hi'],j['closed_lo'],j['closed_hi']) for j in results[h]['all']],flush=True)
    print(q,'elapsed',round(time.perf_counter()-start,3),flush=True)
    (d/f'row_{q}_{n}_{V}.json').write_text(json.dumps(dict(q=q,h=n,vmax=V,updated=results),indent=1))
if __name__=='__main__':
    n,V=map(int,sys.argv[1:3])
    for q in map(int,sys.argv[3:]):run(q,n,V)
