"""Exact small-horizon, synthetic MPC check. Standard library. No file inputs.
One decision has one sample of delay. The plant inductance ratio is ell10/10.
Each scenario has one fixed ratio. The controller uses nominal L throughout.
The nominal sine table is rounded once. Proof is for that rational table.
"""
import itertools, math, json, argparse
from fractions import Fraction as Q
from functools import lru_cache

S=list(itertools.product((-1,0,1),repeat=3))
legal=[[a for a in range(27) if max(abs(i-j) for i,j in zip(s,S[a]))<=1] for s in S]
moves=[[sum(abs(i-j) for i,j in zip(s,r)) for r in S] for s in S]
SCALE=10**8  # e in microvolts, reference in 1e-8 A
A=math.sqrt(2/3)*10000
@lru_cache(None)
def ref(k):
    a,b=[round(10**6*A*math.cos(math.pi*(k/1000-2*p/3))) for p in (0,1)]
    return a,b,-a-b

@lru_cache(maxsize=32768)
def run_step(y,s,k,ell10):
    i,d,D=y
    B=Q(10,1378*ell10)
    u,v=B.numerator,B.denominator
    f=math.lcm(30*v,44)
    assert D%SCALE==0
    p=[18000*D*t+d*abs(t) for t in S[s]]
    e=[a*100*(D//SCALE) for a in ref(k)]
    j=tuple(f*i[n]+u*(f//(30*v))*(30*e[n]-3*i[n]-15*p[n]+5*sum(p)) for n in range(3))
    z=d*f-(f//44)*sum(i[n] for n in range(3) if S[s][n]==0)
    assert sum(j)==0
    return j,z,D*f

def cost(y,t):
    i,d,D=y
    r=ref(t)
    return sum((j-a*(D//SCALE))**2 for j,a in zip(i,r)),d*d,D*D

def normalize(t):
    g=math.gcd(*t)
    return tuple(i//g for i in t) if g else t

def dot(a,x):
    return a[0]*x[0]+a[1]*x[1]+a[2]*x[2]

# A cell consists of the closure's cyclic homogeneous vertices and open cuts.
# t>0 is mandatory, v=u/t, lambda_sw=6 z/(10000 t).
ROOT=(((1,0,0),(0,1,0),(0,0,1)),((1,0,0),))
def cut(cell,h,strict):
    poly,opens=cell
    sign=[dot(h,x) for x in poly]
    if max(sign)<0 or (strict and max(sign)==0):return None
    if min(sign)>0 or (not strict and min(sign)==0):return cell
    if min(sign)<0:
        out=[]
        for j,p in enumerate(poly):
            if sign[j]*sign[j-1]<0:
                out.append(normalize(tuple(abs(sign[j-1])*x+abs(sign[j])*y for x,y in zip(p,poly[j-1]))))
            if sign[j]>=0:out.append(p)
        poly=tuple(dict.fromkeys(out))
        if not poly or any(not any(dot(u,x)>0 for x in poly) for u in opens):return None
        opens=tuple(u for u in opens if any(dot(u,x)==0 for x in poly))
    if strict:opens=opens+(normalize(h),)
    return poly,opens

def witness(cell):
    p,op=cell
    h=normalize(tuple(map(sum,zip(*p))))
    assert h[0]>0 and all(dot(w,h)>0 for w in op)
    return h

def bounds(cell,j):
    p,op=cell
    x=[Q(z[j],z[0]) for z in p if z[0]]
    k=Q(6,10000) if j==2 else Q(1)
    return float(k*min(x)),None if any(z[0]==0 and z[j]>0 for z in p) else float(k*max(x))

def shape(p):
    if len(p)==1:return 0
    a,b=p[:2]
    n=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    return 2 if any(dot(n,x) for x in p[2:]) else 1

def project(cell,scores,a):
    val=scores[a]
    for b,w in scores.items():
        if b==a:continue
        cell=cut(cell,tuple(x-y for x,y in zip(w,val)),b<a)
        if not cell:break
    return cell

@lru_cache(maxsize=16384)
def predict(y,s,k):
    y1=run_step(y,s,k,10)
    tab={}
    for a in legal[s]:
        I,Z,T=cost(run_step(y1,a,k+1,10),k+2)
        tab[a]=I,Z,T*moves[s][a]
    return tab

def start(d):
    return ref(0),d*SCALE,SCALE

def run(H,plants,s0,d0,check=True,limit=None,look=0):
    # Run a finite joint scenario tree without a preliminary incumbent.
    # Hard voltage starts at state 1. Charge m to the transition at k+1.
    assert 0<H<=100 and abs(d0)<=8 and len(set(plants))==len(plants)
    counters=[]
    nodes=cuts=extensions=0
    cells=[(ROOT,ROOT,Q(0),(),0,0)]
    for plant in plants:
        todo=[(p,b,score,history,mm,dd,start(d0),s0,0,0,()) for p,b,score,history,mm,dd in cells]
        stats=[]
        for k in range(H):
            new=[]
            failed=0
            for p,cp,base,history,mm,dd,y,s,sse,m,acts in todo:
                nodes+=1
                y1=run_step(y,s,k,plant)
                if abs(y1[1])>8*y1[2]:continue
                i1,z1,t1=cost(y1,k+1)
                tab=predict(y,s,k)
                # Stability diagnostic only; no effect on the physical tree.
                c0=cp
                if k==0 and c0:c0=cut(c0,(-i1,64*t1-z1,0),False)
                for a in tab:
                    part=project(p,tab,a)
                    if part is None:continue
                    y2=run_step(y1,a,k+1,plant)
                    m2=m+moves[s][a]
                    if abs(y2[1])>8*y2[2] or m2>1777:
                        failed+=1
                        continue
                    I,Z,T=cost(y2,k+2)
                    assert T%t1==0
                    total=sse*(T//t1)+I
                    if limit is not None:
                        cap=limit*3*H*T
                        if total>cap:
                            cuts+=1
                            continue
                        if look and k+1<H:
                            # Relax next action selection, preserving physical adjacency.
                            # Test the best possible next current error at the true L.
                            extensions+=1
                            v3=[cost(run_step(y2,j,k+2,plant),k+3) for j in legal[a]]
                            best3=min(x[0] for x in v3)
                            t3=v3[0][2]
                            if total*(t3//T)+best3>limit*3*H*t3:
                                cuts+=1
                                continue
                    b=project(c0,tab,a) if c0 else None
                    if b:b=cut(b,(i1*(T//t1)-2*I,z1*(T//t1)+64*T-2*Z,0),False)
                    # sse was stored with common denominator t1.
                    new.append((part,b,base,history,mm,max(dd,Q(abs(y2[1]),y2[2]),Q(abs(y1[1]),y1[2])),
                        y1,a,total,m2,acts+(a,)))
            stats.append((k+1,len(new),failed,sum(1 for z in new if z[1])))
            todo=new
            if not todo:break
        counters.append(stats)
        cells=[(p,b,max(base,Q(sse,T*3*H)),hist+(acts,),max(mm,m),dd)
                for p,b,base,hist,mm,dd,y,s,sse,m,acts in todo]
    def report(need):
        rows=[(c[need],*c[2:]) for c in cells if c[need]]
        if not rows:return dict(n=0)
        best=min(c[1] for c in rows)
        opt=[c for c in rows if c[1]==best]
        def aggregate(rows):
            r={}
            for j,name in [(1,'lambda_v'),(2,'lambda_sw')]:
                q=[bounds(t[0],j) for t in rows]
                r[name]=[min(z[0] for z in q),None if any(b is None for _,b in q) else max(b for _,b in q)]
            return r
        g=aggregate(rows)
        desc=[]
        for p,obj,hist,m,d in opt:
            t,u,z=witness(p)
            desc.append(dict(witness=[float(Q(u,t)),float(Q(6*z,10000*t))],
                 ray=[str(x) for x in (t,u,z)],commands=hist,maxM=m,peakV=float(d),
                 vertices=[[str(x) for x in a] for a in p[0]],open_faces=[[str(x) for x in a] for a in p[1]]))
        return dict(n=len(rows),dim=[sum(shape(x[0][0])==j for x in rows) for j in range(3)],hull=g,
               bestRMSE=math.sqrt(best),minimizers=len(opt),optHull=aggregate(opt),opt=desc)
    if check:
        for p,b,score,hist,m,d in cells:
            for cell in (p,b):
                if cell:
                    got=simulate(H,plants,s0,d0,witness(cell))
                    assert got[:4]==(score,hist,m,d) and (cell is p or got[4]),(hist,got)
    return dict(H=H,ell10=plants,s0=s0,switch=S[s0],d0=d0,ref_table=[ref(i) for i in range(H+2)],
                nodes=nodes,cuts=cuts,extensions=extensions,stats=counters,physical=report(0),with_test=report(1))

def simulate(H,plants,s,d,h):
    # Independent forward selection; keep measured energy for optional checks.
    score=Q(0);hist=[];mm=0;dd=0;test=True
    for plant in plants:
        y=start(d);a=s;acts=[];m=0;ss=0
        for k in range(H):
            tab=predict(y,a,k)
            b=min(tab,key=lambda j:(dot(tab[j],h),j))
            y=run_step(y,a,k,plant)
            z=run_step(y,b,k+1,plant)
            i1,z1,t1=cost(y,k+1);I,Z,T=cost(z,k+2)
            dd=max(dd,Q(abs(y[1]),y[2]),Q(abs(z[1]),z[2]))
            m+=moves[a][b];acts.append(b)
            L=h[0]*i1+h[1]*z1
            if k==0 and L>64*h[1]*t1:test=False
            if 2*(h[0]*I+h[1]*Z)>(L+64*h[1]*t1)*(T//t1):test=False
            ss=ss*(T//t1)+I;a=b
        score=max(score,Q(ss,T*3*H));hist.append(tuple(acts));mm=max(m,mm)
    return score,tuple(hist),mm,dd,test

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--H',type=int,default=10);ap.add_argument('--plants',type=int,nargs='+',default=[10,7,13])
    ap.add_argument('--s',type=int,default=22);ap.add_argument('--d',type=int,default=0)
    ap.add_argument('--save',type=str);ap.add_argument('--skip-replay',action='store_true')
    a=ap.parse_args()
    res=run(a.H,a.plants,a.s,a.d,not a.skip_replay)
    for key in ('physical','with_test'):
        print(key,{k:v for k,v in res[key].items() if k!='opt'})
    if a.save:
        with open(a.save,'w',encoding='utf8') as f:json.dump(res,f,indent=2)
