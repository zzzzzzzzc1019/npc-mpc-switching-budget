"""Exact joint early feasibility for a bounded v strip and all nonnegative w.
Strict lower-number tie-break. This is a necessary filter only."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'m2_datafree_r1'))
import cold as c
if not __debug__:raise RuntimeError()
def clip(plant,h,cells,threshold=4000):
    # intersect previous scenarios with every feasible prefix of this one
    nodes=[(p,c.start(0),22) for p in cells]
    visits=0
    for k in range(h):
        new=[]
        visits+=len(nodes)
        for part,x,s in nodes:
            y=c.run_step(x,s,k,plant)
            scores=c.predict(x,s,k)
            for a in scores:
                z=c.run_step(y,a,k+1,plant)
                if abs(z[1])>8*z[2]:continue
                u=c.project(part,scores,a)
                if u:new.append((u,y,a))
        nodes=new
        if len(nodes)>threshold: raise RuntimeError(('unfinished',plant,k,len(nodes)))
        if not nodes:break
    return [p for p,x,s in nodes],visits,k+1
def run(n,micros,plants):
    init=c.cut(c.ROOT,(micros,-1000000,0),False)
    cells=[init]; out=[]
    for plant in plants:
        cells,vsteps,stopped=clip(plant,n,cells)
        info=dict(plant=plant,visits=vsteps,prefix=stopped,count=len(cells))
        if cells:
            r=min(F(v,t) for p in cells for t,v,z in p[0] if t)
            on=[q for p in cells if (q:=c.cut(p,(r.numerator,-r.denominator,0),False))]
            x=c.witness(on[0] if on else cells[0])
            chk=c.simulate(n,plants[:len(out)+1],22,0,x)
            assert chk[3]<=8
            info.update(vinf=float(r),attained=bool(on),mu_floor=(r*10**6).__floor__(),request_max=micros)
            print(info,flush=True)
            info['vinf_exact']=str(r);info['example']=[str(u) for u in x]
        else:print(info,flush=True)
        out.append(info)
        if not cells:break
    return out
if __name__=='__main__':
    n,m,ps=int(sys.argv[1]),int(sys.argv[2]),list(map(int,sys.argv[3:]))
    assert ps and 0<n<=200 and m>0
    result=run(n,m,ps)
    (D/('early_'+'_'.join(sys.argv[1:])+'.json')).write_text(json.dumps(result,indent=2))
