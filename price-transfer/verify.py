"""Two-decision D2 certificates. Python >=3.10, no pip packages, no MATLAB.
Run python -B verify.py from this directory, keeping ../note6 in place.
All comparisons and elimination use outward integer intervals and rationals.
Only display and exact decoding of the binary64 snapshot use floats.
"""
from pathlib import Path
from fractions import Fraction as F
from math import isqrt
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from note6.verify import (S, enclose, add, diff, total, times, scale,
                          step, opts, A, rotate, mag)
if not __debug__:
    raise RuntimeError("Run without -O.")
U = S*10000

def row(x, s, e, r, V):
    # x is the post-latch state, common to all options for this decision.
    out = {}
    for t, m in opts[s]:
        i, d = step(*x, t, e, V)
        z = [diff(a,b) for a,b in zip(i,r)]
        out[t] = total(times(a,a) for a in z), times(d,d), m, (i,d)
    return out

def score(item, v):
    I,D,m,x = item
    return add(I,scale(D,v.numerator,v.denominator))

def strict(row, t, kind, v, p):
    # p is actual w or epsilon. Demand strict margins to avoid tie dependence.
    assert v>=0 and p>=0
    f = {a:score(y,v) for a,y in row.items()}
    m = row[t][2]
    if kind=='W':
        return all(6*(f[a][0]-f[t][1])+(row[a][2]-m)*p*U>0
                   for a in row if t!=a)
    assert kind=='E'
    if f[t][1]-min(c[0] for c in f.values()) >= p*U:
        return False
    h = min(c[1] for c in f.values())
    return all(f[a][0]-h>p*U if y[2]<m else
               (a==t or y[2]>m or f[a][0]>f[t][1])
               for a,y in row.items())

def intersect(lines):
    """Closed interval of v>=0 satisfying a+b*v>=0. None as hi means infinity."""
    l,h = F(0),None
    for a,b in lines:
        if b>0: l=max(l,F(-a,b))
        elif b<0:
            r=F(-a,b)
            h=r if h is None else min(h,r)
        elif a<0: return None
        if h is not None and l>h: return None
    return l,h

def outer(path, kind):
    """Return False only with a certificate of impossibility, all v,w,eps>=0.
    Include all ties in W, relax same-count ties in E. Strict E comparisons
    with fewer openings follow from E's prescribed decision rule.
    """
    same,lo,hi = [],[(0,0,1)],[]
    for R,t in path:
        I,D,m,_=R[t]
        for a,(J,H,n,_) in R.items():
            if a==t: continue
            A,B = J[1]-I[0], H[1]-D[0]
            if n==m: same.append((A,B))
            if kind=='W':
                # Necessary: A+Bv+(n-m)*w*U/6 >= 0.
                if n>m: lo.append((-A,-B,n-m))
                if n<m: hi.append((A,B,m-n))
            else:
                # eps*U >= (I_lo-J_hi)+(D_lo-H_hi)*v.
                lo.append((-A,-B,1))
                if n<m:
                    same.append((A,B))
                    hi.append((R,J[1],H[1]))
    if kind=='W':
        return intersect(same+[(d*c-a*f,e*c-b*f)
                         for a,b,c in lo for d,e,f in hi]) is not None
    assert kind=='E'
    # For every L=a+bv in lo and every cheaper rival z, need
    # L < max_j [F_z^hi(v)-F_j^lo(v)]. Each forbidden set is an interval.
    domain = intersect(same)
    if domain is None: return False
    l,h=domain
    bad=[]
    for R,d,e in hi:
        for a,b,_ in lo:
            gap=intersect((a+I[0]-d,b+D[0]-e) for I,D,_,_ in R.values())
            if gap is None: continue
            u,v=gap
            if u<=l and (v is None or (h is not None and v>=h)): return False
            bad.append(gap)
    for u,v in sorted(bad,key=lambda pair:pair[0]):
        if u>l: return True
        if v is None: return False
        l=max(l,v)
        if h is not None and l>=h: return False
    return True

def measured(data,rad=F(0)):
    # Delta bound applies after centering to each component of i,e,r and
    # to d and V. Outward intervals allow all such simultaneous changes.
    def box(x):
        return enclose(x-rad)[0],enclose(x+rad)[1]
    def center(key):
        a=[F(float.fromhex(w)) for w in data[key]]
        return [box(w-sum(a)/3) for w in a]
    u,l=[F(float.fromhex(data[key])) for key in ('up','down')]
    e=center('e');r=center('r');V=box(u+l);s=data['old']
    x=step(center('i'),box(u-l),s,e,V)
    return (x,s,rotate(e),rotate(rotate(r)),V),data['p'],data['q'],0

def enumerate_paths(case):
    (x,s,e,r,V),p,q,prev=case
    R=row(x,s,e,r,V)
    e2=rotate(e);r2=rotate(r)
    for t,(I,D,m,y) in R.items():
        H=row(y,t,e2,r2,V)
        for u,(J,G,n,z) in H.items():
            # Score samples k+2 and k+3. Check also the common k+1 latch.
            M=max(prev,p+m,q+m+n)
            d=max(mag(x[1]),mag(y[1]),mag(z[1]))
            dl=max(min(abs(a),abs(b)) if a*b>0 else 0
                   for a,b in [x[1],y[1],z[1]])
            yield (t,u),M,dl,d,add(I,J),[(R,t),(H,u)]

def show_rms(z):
    assert z[0]>=0
    lo=isqrt(z[0]*10**18//(6*S))
    hi=isqrt(z[1]*10**18//(6*S))+1
    def digits(x):return f'{x//10**9}.{x%10**9:09d}'
    return '['+digits(lo)+', '+digits(hi)+']'

def certify(paths,B,kind,control,seq,adaptive=False):
    """An explicit strict optimizer and universal exclusion of every
    other legal word with a possibly better or equal SSE.
    """
    controls=[tuple(map(F,row)) for row in control]
    if not adaptive: assert controls[0]==controls[-1]
    assert len(controls) in [1,2]
    if len(controls)==1:controls*=2
    _,M,_,dh,z,path=next(w for w in paths if w[0]==seq)
    assert M<=B and dh<=8*S
    for (R,t),(v,p) in zip(path,controls):
        assert strict(R,t,kind,v,p), (seq,t,'witness')
    excluded=0
    for actions,peak,dl,_,y,g in paths:
        if actions==seq or peak>B or dl>8*S or y[0]>z[1]: continue
        impossible=(not all(outer([row],kind) for row in g) if adaptive
                    else not outer(g,kind))
        assert impossible,(kind,seq,B,actions,show_rms(y),show_rms(z))
        excluded+=1
    label=kind+('1' if adaptive else '0')
    print(B,label,seq,'M',M,'rms',show_rms(z),'excluded',excluded)
    return z

def local(rad=F(0)):
    data=json.loads(Path(__file__).with_name('seed.json').read_text(encoding='utf8'))
    case=measured(data,rad)
    paths=list(enumerate_paths(case))
    print('E03 k=3633, radius',rad,'legal words',len(paths))
    rows=[]
    for B,kind,controls,seq in [
        (1652,'W',[('.4','.010')],(17,17)),
        (1652,'E',[('.4','.005')],(8,17)),
        (1652,'W',[('.4','.010'),('.4','.010')],(17,17)),
        (1652,'E',[('.4','.001'),('.4','.004')],(17,17)),
        (1653,'W',[('.4','.017')],(8,14)),
        (1653,'E',[('.4','.00228')],(17,14)),
        (1653,'W',[('6','.003'),('.4','.003')],(5,4)),
        (1653,'E',[('6','.001'),('.4','.001')],(5,4))]:
        rows.append(certify(paths,B,kind,controls,seq,len(controls)>1))
    assert rows[0][1]<rows[1][0] and rows[4][0]>rows[5][1]
    assert rows[6][1]<rows[5][0]
    # With one common v no choice of time-varying w or eps can achieve (5,4).
    # This follows from same-opening-count competitors alone.
    winning=next(g for a,_,_,_,_,g in paths if a==(5,4))
    bands=[]
    for R,t in winning:
        bands.append(intersect((J[1]-R[t][0][0],H[1]-R[t][1][0])
                     for J,H,n,_ in R.values() if R[t][2]==n))
    assert bands[0][0]>bands[1][1]
    print('necessary v first >= %.8f, second <= %.8f (rounded)' %
          (float(bands[0][0]),float(bands[1][1])))
    return paths

def prefix(v2,eps2,amp,change,k):
    # Initialise i=r and generate k decisions from two fixed E phases.
    # The constant bus is nominal. e,r rotate one grid step each time.
    V=enclose(18000)
    e=[enclose(a) for a in (0,-7071,7071)]
    r=[enclose(a) for a in (0,-amp,amp)]
    s=A.index((0,-1,1));x=step(r,enclose(0),s,e,V)
    e=rotate(e);r=rotate(rotate(r))
    ms=[];ss=[];D=mag(x[1])
    for j in range(k):
        R=row(x,s,e,r,V)
        v,eps=(F(3,2),F(21,10000)) if j<change else (v2,eps2)
        f={a:score(y,v) for a,y in R.items()}
        base=min(b[1] for b in f.values())
        t=min((z[2],f[a][1],a) for a,z in R.items()
              if f[a][1]-base<=U*eps)[2]
        assert strict(R,t,'E',v,eps),('indeterminate',j,t)
        I,_,m,x=R[t];s=t
        D=max(D,mag(x[1]));ms.append(m);ss.append(I)
        e=rotate(e);r=rotate(r)
    P=[0]
    for a in ms: P.append(P[-1]+a)
    prev=max(b-a for a,b in zip(P,P[2000:]))
    p,q=sum(ms[-1999:]),sum(ms[-1998:])
    print('prefix',k,'v',v2,'eps',eps2,'amp',amp,'change',change,
          'previous peak',prev,'p,q',p,q,'peak V <=',float(F(D,S)))
    assert D<=8*S
    return ((x,s,e,r,V),p,q,prev),total(ss[-1998:])

def project():
    case,pre=prefix(F(2),F('.001766'),F('70.03'),2200,4618)
    assert case[1:]==(1775,1775,1776)
    paths=list(enumerate_paths(case))
    assert len(paths)==175
    print(len(paths),'legal words')
    def check(variants):
        vals=[]
        for B,kind,p,seq in [
            (1776,'W',['.017'],(9,9)),
            (1776,'E',['.003'],(9,12)),
            (1776,'W',['.017','.017'],(9,9)),
            (1776,'E',['.003','.003'],(9,12)),
            (1777,'W',['.0042'],(21,21)),
            (1777,'E',['.001'],(12,21)),
            (1777,'W',['.0042','.0042'],(21,21)),
            (1777,'E',['.0007','.0014'],(21,21)),
            (1778,'W',['.0025'],(21,22)),
            (1778,'E',['.0005'],(21,22))]:
            z=certify(variants,B,kind,[('.4',w) for w in p],seq,len(p)>1)
            vals.append(z)
            # e_window^2 = SSE / (3*2000), i.e. divide two-decision mean by 1000.
            print('  last 2000',show_rms(scale(add(pre,z),1,1000)))
        assert vals[0][0]>vals[1][1] and vals[4][1]<vals[5][0]
    check(paths)
    # For B=1776, action 12 is not W-expressible on the second decision.
    assert not outer([next(g for a,_,_,_,_,g in paths if a==(9,12))[1]],'W')
    # For B=1777, each E target is individually available but the pair is not.
    g=next(g for a,_,_,_,_,g in paths if a==(21,21))
    assert all(outer([z],'E') for z in g) and not outer(g,'E')
    for R,t in g:
        f={a:score(y,F(2,5)) for a,y in R.items()}
        m=R[t][2]
        base=min(b[0] for b in f.values())
        top=min([b[0] for a,b in f.items() if R[a][2]<m],default=None)
        print('epsilon endpoints (rounded)',(f[t][0]-base)/U,
              (top-base)/U if top is not None else 'inf')


def other():
    case,pre=prefix(F('.8'),F('.001346'),F('73.12'),2400,4336)
    assert case[1:]==(1775,1775,1776)
    paths=list(enumerate_paths(case))
    assert len(paths)==245
    print(len(paths),'legal words')
    rows=[]
    for B,kind,p,seq in [
        (1776,'W',['.012'],(23,23)),
        (1776,'E',['.004'],(22,19)),
        (1776,'W',['.012','.012'],(23,23)),
        (1776,'E',['.002','.004'],(23,23)),
        (1777,'W',['.0175'],(22,20)),
        (1777,'E',['.0027'],(23,20)),
        (1777,'W',['.0175','.0175'],(22,20)),
        (1777,'E',['.0027','.0027'],(23,20))]:
        z=certify(paths,B,kind,[('.4',w) for w in p],seq,len(p)>1)
        rows.append(z)
        print('  last 2000',show_rms(scale(add(pre,z),1,1000)))
    assert rows[0][1]<rows[1][0] and rows[4][0]>rows[5][1]
    assert not outer([next(g for a,_,_,_,_,g in paths if a==(23,20))[1]],'W')
    assert not outer(next(g for a,_,_,_,_,g in paths if a==(23,23)),'E')

if __name__=='__main__':
    other()
    project()
    local()
    local(F(1,200))
    print('PASS')
