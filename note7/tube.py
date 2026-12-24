"""Test a *fixed* action word on a continuous interval of constant L.
Normalized reciprocal L is a single common indeterminate throughout the continuation."""
from audit import *
zero=(0,0);unit=(-S,S)
def coef(a,c):
    x,y=a
    return div(min(x*c.numerator,y*c.numerator),max(x*c.numerator,y*c.numerator),c.denominator)
def hull(p):
    s=p[-1]
    for c in reversed(p[:-1]):s=plus(c,mul(unit,s))
    return s
def total(zs):
    x=y=0
    for a,b in zs:x+=a;y+=b
    return x,y
def propagate(P,s,e,g0,g1):
    # Coefficients 0..n-1, followed by interval-valued coefficient of order n.
    new=[]
    for k,(a,b) in enumerate(pole[s]):
        flux=minus(e[k],plus(coef(V,F(a,6)),coef(P[3][0],F(b,6))))
        q=[coef(minus(flux,coef(P[k][0],F(1,10))),F(1,1378))]
        for ix,dx in zip(P[k][1:],P[3][1:]):
            q.append(coef(plus(coef(ix,F(-1,10)),coef(dx,F(-b,6))),F(1,1378)))
        t=[plus(x,plus(coef(v,g0),coef(prev,g1))) for x,v,prev in zip(P[k],q,[zero]+q)]
        t[-1]=plus(t[-1],mul(unit,coef(q[-1],g1)))
        new.append(t)
    new.append([minus(d,coef(total(P[k][j] for k in npidx[s]),F(1,44))) for j,d in enumerate(P[3])])
    return new
def loadword(n):
    with (out/'K3_bands.csv').open() as stream:
        return [int(x['t']) for x in csv.DictReader(stream) if int(x['word'])==n]
def check(n,l,u,order=5,trace=None,special=None,errors=None):
    word=loadword(n);assert len(word)==3970
    P=[[x]+[zero]*order for x in i0+[d0]]
    state=initial
    g0=(1/u+1/l)/2;g1=(1/l-1/u)/2
    ms=z['on'].copy()
    peak=max(box(F(z['peak_prior']))[1],*map(abs,neutral(i0,d0,state[2])))
    seq=[]
    for j,t in enumerate(word,30):
        e,ne,r=E[j-30];i,d,s=state
        # Only use prediction bands from steps; actual state comes from propagate.
        choices=list(steps(state,j,F(1),target=t))
        w=next((it for it in choices if it[0]==t),None)
        if w is None:raise ArithmeticError(('not certified',j))
        _,m,_,(left,right),_,_=w
        if special is not None and j in (436,587,1061,1283,1744,3680):
            special[j]=(P,s,t,g0,g1)
        P=propagate(P,s,e,g0,g1)
        v=list(map(hull,P))
        if errors is not None and j>=2001:
            ref=E[j-31][2]  # reference at j+1
            errors.append(total(sq(minus(x,y)) for x,y in zip(v[:3],ref)))
            if j==3999:
                last=propagate(P,t,ne,g0,g1)
                errors.append(total(sq(minus(hull(x),y)) for x,y in zip(last[:3],r)))
        state=(v[:3],v[3],t)
        D2=neutral(v[:3],v[3],t)
        if trace is not None:trace.append((j+2,max(0,D2[0],-D2[1]),max(D2[1],-D2[0]),m))
        peak=max(peak,D2[1],-D2[0]);ms.append(m)
        assert peak<=8*S,(j,peak/S)
        seq.append((j,left,right))
    win=max(sum(ms[k:k+2000]) for k in range(2001))
    assert win<=1777
    return seq,peak,win
