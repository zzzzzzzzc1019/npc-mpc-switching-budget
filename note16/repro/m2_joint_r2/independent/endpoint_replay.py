"""Exact independent cross-check of fixed-q prefix witnesses, without any polygon code or plant data."""
from fractions import Fraction as F
from pathlib import Path
import itertools,json
from functools import lru_cache
if not __debug__:raise RuntimeError("asserts required")
here=Path(__file__).resolve().parent
tab=(here.parents[1]/"m2_joint_r1"/"input.txt").read_text().splitlines()[1:]
r=[tuple(map(int,row.split())) for row in tab]
S=list(itertools.product((-1,0,1),repeat=3))
index=range(3)
leg=[[j for j,b in enumerate(S) if max(abs(a[t]-b[t]) for t in index)<=1] for a in S]
Y=(r[0],0,100000000)
def next_x(X,s,k,ell):
    i,d,n=X
    assert sum(i)==0 and n%10**8==0
    z=[x*18000*n+abs(x)*d for x in s]
    base=3*1378*ell
    ii=[44*(i[t]*(base-3)+30*r[k][t]*(n//10**6)-15*z[t]+5*sum(z)) for t in index]
    return tuple(ii),base*(44*d-sum(i[t] for t in index if s[t]==0)),n*base*44
@lru_cache(maxsize=4096)
def candidates(X,p,k,q):
    y=next_x(X,S[p],k,10)
    line=[]
    for j in leg[p]:
        x,d,n=next_x(y,S[j],k+1,10)
        m=sum(abs(S[p][t]-S[j][t]) for t in index)
        base=sum((x[t]-r[k+2][t]*(n//10**8))**2 for t in index)
        line.append((600*base+n*n*q*m,600*d*d,j))
    return line
def evaluate(v,q,h):
    def trial(ell):
        s=22
        X=Y
        tie=[]
        for k in range(h):
            vals=[(v.denominator*a+v.numerator*b,j) for a,b,j in candidates(X,s,k,q)]
            score,j=min(vals)
            winners=[n for a,n in vals if score==a]
            if len(winners)>1:tie.append([k,winners])
            X=next_x(X,S[s],k,ell)
            s=j
            _,d,n=next_x(X,S[s],k+1,ell)
            if abs(d)>8*n:
                return dict(ell=ell/10,decision=k,state=k+2,V=float(F(d,n)),ties=tie)
        return dict(ell=ell/10,decision=-1,ties=tie)
    return [trial(e) for e in [7,10,13]]
def inside(v,rows):
    for x in rows:
        l=F(x["lo_frac"]);u=F(x["hi_frac"])
        if (l<v or (l==v and x['closed_lo'])) and (u>v or (u==v and x['closed_hi'])):return True
    return False
def main():
    stats=[]; evidence=[]
    for q in [8531,7423,7054,6780]:
        target=here.parent/f'row_{q}_96_2.json'
        t=json.loads(target.read_text())
        for h in [26,40,96]:
            rows=t['updated'][str(h)]['all']
            cuts=sorted({F(row[a+'_frac']) for a in ['lo','hi'] for row in rows}|{F(0),F(2)})
            tested=set(cuts)
            for a,b in zip(cuts,cuts[1:]):
                tested.add((a+b)/2)
            for c in cuts[1:-1]:
                tested.add(c-F(1,10**11));tested.add(c+F(1,10**11))
                p=c*10**6//1
                tested.add(F(p,10**6));tested.add(F(p+1,10**6))
            for v in sorted(tested):
                data=evaluate(v,q,h)
                valid=all(d['decision']==-1 for d in data)
                assert valid==inside(v,rows),(h,q,v,data)
                if q==8531 and h in (26,40) and 0<v<2:
                    evidence.append(dict(q=q,h=h,v=float(v),exact_cut=v in cuts,passes=valid,data=data))
            stats.append(dict(q=q,h=h,tested=len(tested)))
    E=(F(1003,1000)**182-1)*F(1000,3)*F(1,10**13)
    assert E<F(25,10**12)
    out=dict(tested=sum(x['tested'] for x in stats),each=stats,sample=evidence,rounding_error_i=float(E),rounding_error_d=float(8*E))
    print(out['tested'],out['rounding_error_i'],out['rounding_error_d'])
    (here/'endpoint_replay.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
