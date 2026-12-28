"""Cold-start finite-window check with bounded integer propagation.
The table in cold.ref, not a measured trajectory, is the exact input.
Rates hv/hw below only round trial values, they do not delimit the search domain.
"""
from fractions import Fraction as Q
from math import isqrt
import json
from cold import S, moves, legal, ref, SCALE
T=10**32
H=4000
V=18000*T
r=[tuple(x*(T//SCALE) for x in ref(k)) for k in range(H+2)]
E=[tuple(x*100 for x in t) for t in r]
C=[[5*V*(sum(s)-3*a) for a in s] for s in S]
Z=[[5*(sum(map(abs,s))-3*abs(a)) for a in s] for s in S]
O=[[j for j in range(3) if not t[j]] for t in S]
def ceildiv(p,q):return -((-p)//q)
def step(y,j,k,p):
    # integer centres, componentwise error radii. Ts/L = 10/(1378*p).
    x,d,ex,ed=y
    b=1378*p
    i=tuple(x[n]+(30*E[k][n]-3*x[n]+C[j][n]+Z[j][n]*d)//(3*b) for n in range(3))
    dv=d-sum(x[n] for n in O[j])//44
    return i,dv,ex+ceildiv(10*ed,3*b)+1,ed+ceildiv(len(O[j])*ex,44)+1

def err(y,k):
    i,d,ei,ed=y
    u=[a-b for a,b in zip(i,r[k])]
    return sum(t*t for t in u),ei*(2*sum(map(abs,u))+3*ei),d*d,ed*(2*abs(d)+ed)
def select(y,s,k,iv,iw):
    tmp=step(y,s,k,10)
    cand=[]
    for a in legal[s]:
        I,eI,D,eD=err(step(tmp,a,k+1,10),k+2)
        val=6000000*I+6*iv*D+10000*iw*moves[s][a]*T*T
        delta=6000000*eI+6*iv*eD
        cand.append((val,a,delta,D,eD))
    val,b,d,Zb,eb=min(cand)
    # Largest integer in 1e-12 relative units passing this strict gap test.
    radius=10**12-1
    for u,a,z,Za,ea in cand:
        if a==b:continue
        # Zero vectors have identical physical scores for exactly balanced currents.
        if b in (0,13,26) and a in (0,13,26):
            if (iw*moves[s][b],b)<(iw*moves[s][a],a):continue
        gap=u-z-val-d
        if gap<=0:raise ArithmeticError(('unresolved comparison',k,b,a))
        scale=6*iv*(abs(Za-Zb)+eb+ea)+10000*iw*abs(moves[s][a]-moves[s][b])*T*T
        if scale:radius=min(radius,(gap*10**12-1)//scale)
    return b,radius
def simulate(p,iv,iw):
    s=22;y=(r[0],0,0,0)
    sums=[0]; ss=ee=0; peak=0; peaklo=0
    radius=10**12; where=None
    for k in range(H):
        j,rad=select(y,s,k,iv,iw)
        if rad<radius:radius=rad;where=k
        sums.append(sums[-1]+moves[s][j])
        y=step(y,s,k,p)
        y2=step(y,j,k+1,p)
        peak=max(peak,abs(y2[1])+y2[3])
        peaklo=max(peaklo,abs(y2[1])-y2[3])
        if k>=2000:
            I,eI,_,_=err(y2,k+2)
            ss+=I;ee+=eI
        s=j
    m=max(sums[j+2000]-sums[j] for j in range(2001))
    lo=isqrt(max(0,ss-ee)*10**18//(6000*T*T))
    hi=isqrt((ss+ee)*10**18//(6000*T*T))+1
    return dict(ell=p/10,M=m,Dlo_nV=peaklo*10**9//T,Dhi_nV=ceildiv(peak*10**9,T),
                Rlo_nA=lo,Rhi_nA=hi,pass_upper=bool(m<=1777 and peak<=8*T),
                rel_ticks=radius,binding_k=where,fail=bool(m>1777 or peaklo>8*T))

def trial(iv,iw):
    rows=[simulate(p,iv,iw) for p in [10,7,13]]
    d=dict(iv=iv,iw=iw,scenarios=rows,feasible=all(r['pass_upper'] for r in rows))
    dt=min(x['rel_ticks'] for x in rows)
    d['relative_ticks']=dt
    d['integer_radii']=[a*dt//10**12 for a in [iv,iw]]
    print(iv,iw,d['feasible'],[(x['M'],x['Dhi_nV']/1e9,x['Rhi_nA']/1e9) for x in rows],dt,d['integer_radii'],flush=True)
    return d

def generate():
    # One adjacent voltage step in one leg after removing the common component.
    A2=Q(9000**2*2,1378**2*3)
    v=A2/64
    w=6*A2/10000
    for i,j in [(1,1),(1,Q(1,2)),(2,Q(1,2)),(2,1),(4,Q(1,2)),(4,1)]:
        yield round(v*i*10**6),round(w*j*10**6)
if __name__=='__main__':
    rows=[]
    for v,w in generate():
        rows.append(trial(v,w))
    with open('window.json','w',encoding='utf8') as f:json.dump(rows,f,indent=2)
