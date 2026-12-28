"""Directed-interval proof for e=127422. No candidate grid is an input."""
from fractions import Fraction as F
from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'confirm'))
import dualcheck as d
if not __debug__:raise SystemExit("Assertions required")
L=F('7411.875643913443')
H=F('7411.875643913444')
E=127422
LT=1940
V=1063000
T=10**12
def digits(t,k=12):
    return f'{t//(10**k)}.{t%10**k:0{k}d}'
def enclosure(a,b,k=24):
    return [digits(a.numerator*10**k//a.denominator,k),
            digits(-((-b.numerator*10**k)//b.denominator),k)]
def prove(right,*,rat=F(E,10),critical=LT,labels=(1,2),bracket=(L,H),outer=(None,7412)):
    """Check either branch, excluding only the single pair at the critical sample."""
    g0,g1=labels
    assert labels[0]!=labels[1]
    assert (outer[0] is None or outer[0]<=bracket[0]) and (outer[1] is None or outer[1]>=bracket[1])
    tests=[d.center(V,q) for q in bracket]
    if outer[right] is not None:tests.append(d.center(V,outer[right]))
    actions=[]
    x,h,s=d.x0,d.h0,d.s0
    counts=[0]
    for t in d.snap['on']:counts.append(counts[-1]+t)
    Slo=Shi=M=0; witness=None
    dmax=F(d.snap['peak_prior'])
    separation=extra=F(10**9)
    bind=None
    for k,(e,ne,r) in enumerate(d.sources(),30):
        cells=d.cells(x,h,s,e,ne,r)
        a,m,_,ip,_,zp=d.select(cells,tests[right])
        if k==critical:
            label={t[0]:t for t in cells}
            _,m1,l1,u1,z1,w1=label[g0]
            _,m2,l2,u2,z2,w2=label[g1]
            assert m1>m2 and a==labels[right]
            denom=1000*(m1-m2)
            alpha_lo=F(1000*(l2-u1)+1063*(z2-w1),denom)
            alpha_hi=F(1000*(u2-l1)+1063*(w2-z1),denom)
            assert bracket[0]<alpha_lo<=alpha_hi<bracket[1]
            bind=dict(k=k,locked=s,locked_state=d.states[s],m1=m1//d.SS,m2=m2//d.SS,
                      choice1=d.states[g0],choice2=d.states[g1],alpha48=enclosure(alpha_lo,alpha_hi,48),
                      F1=enclosure(F(1000*l1+1063*z1,600000*d.SS),F(1000*u1+1063*w1,600000*d.SS)),
                      F2=enclosure(F(1000*l2+1063*z2,600000*d.SS),F(1000*u2+1063*w2,600000*d.SS)))
        for j,n,l,_,z,_ in cells:
            if j==a or k==critical and j in labels:continue
            for idx,(den,v,q) in enumerate(tests):
                gap=(l-ip)*den+(z-zp)*v+(n-m)*q
                assert gap>0,(right,k,a,j)
                div=600*den*d.SS
                if idx==2:
                    if gap*extra.denominator<div*extra.numerator:extra=F(gap,div)
                elif gap*separation.denominator<div*separation.numerator:
                    separation=F(gap,div)
        actions.append(a)
        counts.append(counts[-1]+m//d.SS)
        if k>=1999:
            z=counts[-1]-counts[k-1999]
            M=max(M,z)
            if z>1777 and not witness:witness=[k-1999,k,z]
        x,h=d.step(x,h,s,e,rat);s=a
        yt,ht=d.step(x,h,s,ne,rat)
        dmax=max(dmax,F(max(map(abs,h+ht)),d.S))
        if k>=2000:
            ls,us=d.norm(yt,r)
            Slo+=ls;Shi+=us
    assert len(actions)==3970
    report=dict(critical_choice=actions[critical-30],alt_gap_lower=digits(d.scaled(separation)),
                M=M,first_failure=witness,peak_Dhi=digits(d.upper(dmax)),
                MSE=enclosure(F(Slo,6000*d.SS),F(Shi,6000*d.SS),12))
    if outer[right] is not None:report['alt_gap_outer_lower']=digits(d.scaled(extra))
    return bind,actions,report
def main():
    event,x,left=prove(0)
    evt,y,right=prove(1)
    assert event==evt
    assert left['critical_choice']<right['critical_choice']
    assert next(k for k,t in enumerate(zip(x,y),30) if t[0]!=t[1])==LT
    data=dict(v6=V,e5=E,left_q=digits(d.scaled(L)),inner_right_q=digits(d.scaled(H)),right_q='7412',at=event,
              left_including_tie=left,right_excluding_tie=right)
    print(json.dumps(data,indent=2),flush=True)
    assert left['M']>1777 and right['M']<=1777 and F(right['peak_Dhi'])<=8
    (here/'critical.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()
