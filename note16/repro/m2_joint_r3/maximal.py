"""Exact connected validity component for the R2 line. No MAT input or historical seed U.
Cases: lower (exists v<=L feasible in all three at 35); germ (right limit fails at 96);
band (some 0<v-L<=eta fails at 96). Each output projection respects endpoint inclusion.
"""
from pathlib import Path
from fractions import Fraction as F
import sys,math,json,time
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parent/'m2_joint_r2'))
from edge import c,A,B,C,d0,d1,vline,clip
from exact_row import common,squash,meet,serialize
from proof_points import trace
if not __debug__:raise RuntimeError('enable assertions')
P=(7,10,13)
def section(lo,hi):
    lo,hi=F(lo),F(hi)
    u=c.cut(c.ROOT,(-lo.numerator,0,600*lo.denominator),False)
    return c.cut(u,(hi.numerator,0,-600*hi.denominator),False)
def qproj(cell):
    vts,op=cell
    assert all(t>0 for t,v,z in vts)
    qs=[F(600*z,t) for t,v,z in vts]
    l,h=min(qs),max(qs)
    def inclusion(q):
        return all(any(p==q and c.dot(k,x)>0 for p,x in zip(qs,vts)) for k in op)
    return l,h,inclusion(l),inclusion(h)
def lower(l,r,h):
    root=c.cut(section(l,r),(-A,-B,-C),False)
    live=[root];hist=[]
    for p in P:
        live,n,k=clip(p,h,live,50000)
        hist.append([p,len(live),n,k])
        if not live:break
    return squash([qproj(a) for a in live]),hist
def band(l,r,n,p,eps):
    root=c.cut(section(l,r),(A,B,C),True)
    root=c.cut(root,(B*eps.numerator-A*eps.denominator,-B*eps.denominator,-C*eps.denominator),False)
    live=[(root,c.start(0),22)]
    bad=[];visits=0
    for k in range(n):
        nxt=[]
        for poly,x,s in live:
            visits+=1
            y=c.run_step(x,s,k,p)
            tab=c.predict(x,s,k)
            for a in tab:
                z=c.project(poly,tab,a)
                if not z:continue
                _,dv,t=c.run_step(y,a,k+1,p)
                if abs(dv)>8*t:bad.append((k+1,qproj(z),a))
                else:nxt.append((z,y,a))
        live=nxt
        if not live:break
    return bad,visits
def half(I,a,b,strict):
    # a+b*q >0 (strict), or >=0
    if not b:return I if a>0 or (a==0 and not strict) else None
    t=-a/b
    lo,hi,x,y=I
    return meet(I,(t,hi,not strict,True) if b>0 else (lo,t,True,not strict))
def germ(l,r,n,p):
    # Compare value then v slope then ID; no finite perturbation used.
    live=[((F(l),F(r),True,True),c.start(0),22)]
    bad=[];vis=0
    for k in range(n):
        nxt=[]
        for part,x,s in live:
            vis+=1
            y=c.run_step(x,s,k,p);tab=c.predict(x,s,k)
            for a,(u,v,z) in tab.items():
                win=part
                for j,(e,f,g) in tab.items():
                    if j==a:continue
                    win=half(win,e-u+(f-v)*d0,F(g-z,600)+(f-v)*d1,(f,j)<(v,a))
                    if not win:break
                if not win:continue
                _,dv,t=c.run_step(y,a,k+1,p)
                if abs(dv)>8*t:bad.append((k+1,win,a))
                else:nxt.append((win,y,a))
        live=nxt
        if not live:break
    return bad,vis
def comp(lo,hi,bad,q0=8531):
    left,right=F(lo),F(hi);x=y=True
    for l,h,a,b in squash(bad):
        if h<q0 or h==q0 and not b:left,x=h,not b
        elif l>q0 or l==q0 and not a:
            right,y=l,not a;break
        else: raise RuntimeError('seed no longer covered')
    return (left,right,x,y)
def codes(I):
    l,r,u,v=I
    return [math.ceil(l) if u else math.floor(l)+1,math.floor(r) if v else math.ceil(r)-1]
def run(lo,hi,n=96):
    out=dict(span=[lo,hi],h_lower=35,h_upper=n,strip_width="1/1000")
    x,stats=lower(lo,hi,35)
    print('lower failures',stats,[(float(a),float(b),i,j) for a,b,i,j in x],flush=True)
    out['below']=serialize(x);out['lower_work']=stats
    sets=[]
    for name,fn in [('germ',germ),('band',lambda l,r,h,p:band(l,r,h,p,F(1,1000)))]:
        defects=x[:];stats=[]
        for p in P:
            rows,vis=fn(lo,hi,n,p);fail=squash([z for k,z,a in rows])
            defects+=fail
            stats.append(dict(p=p,visits=vis,failed_projections=serialize(fail)))
        m=comp(lo,hi,defects);sets.append(m)
        print(name,float(m[0]),float(m[1]),m[2:],codes(m),[s['visits'] for s in stats],flush=True)
        out[name]=dict(component=serialize([m])[0],integer=codes(m),by_plant=stats)
        assert lo<m[0] and m[1]<hi
    assert meet(*sets)==sets[1]
    (d/'maximal.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':run(7200,10200)
