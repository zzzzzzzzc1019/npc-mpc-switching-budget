"""Verify all integer q and the full affine lower exclusion / upper strip.
Uses its own integer dynamics and clipped homogeneous coordinates (t,v*t,q*t)."""
from endpoint_replay import *
from math import gcd
raw=json.loads((here.parent/'edge.json').read_text())
d0=F(raw['v_coeff'])
d1=F(raw['code_coeff'])
assert d1>0 and d1*10**6==F(raw['w_coeff'])
def line(q):return d0+d1*q
@lru_cache(maxsize=4000)
def tab(X,p,k):
    y=next_x(X,S[p],k,10)
    rows={}
    for j in leg[p]:
        x,d,n=next_x(y,S[j],k+1,10)
        m=sum(abs(S[p][t]-S[j][t]) for t in index)
        e=sum((x[t]-r[k+2][t]*(n//10**8))**2 for t in index)
        rows[j]=(600*e,600*d*d,n*n*m)
    return rows
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def val(v,q,tr):return (tr[0]+q*tr[2])*v.denominator+tr[1]*v.numerator
def trial(v,q,h,ell):
    p=22;X=Y;acts=[];ties=[]
    for k in range(h):
        rows=tab(X,p,k)
        zz=[(val(v,q,f),j) for j,f in rows.items()]
        g,a=min(zz)
        winners=[j for y,j in zz if y==g]
        if len(winners)>1:ties.append([k,winners])
        if k==25 and ell==7:
            i,z,m=sub(rows[9],rows[22])
            assert p==18 and z>0 and F(-i,z)==d0 and F(-m,z)==d1
        X=next_x(X,S[p],k,ell)
        p=a
        acts.append(a)
        _,d,n=next_x(X,S[p],k+1,ell)
        if abs(d)>8*n:return k+2,acts,ties
    return None,acts,ties
def integer_grid():
    out=[]
    for h,l,b in [(35,8429,8714),(96,8457,8623)]:
        codes=[];details=[]
        for q in range(l,b+1):
            u=line(q)
            p=(u*10**6).__floor__()+1
            codes.append(p)
            for v in [F(p-1,10**6),u]:
                state,actions,ties=trial(v,q,h,7)
                assert state is not None and state<=36,(h,q,state)
                if v==u:assert [25,[9,22]] in ties
                details.append(state)
            for ell in [7,10,13]:
                state,actions,ties=trial(F(p,10**6),q,h,ell)
                assert state is None,(h,q,ell,state)
        out.append(dict(h=h,q=[l,b],n=len(codes),first_min=min(codes),first_max=max(codes),
                        first_8531=codes[8531-l],fail_at=sorted(set(details))))
        print(out[-1],flush=True)
    return out
if __name__=='__main__':
    grid=integer_grid()
    (here/'edge_grid.json').write_text(json.dumps(grid,indent=2))
