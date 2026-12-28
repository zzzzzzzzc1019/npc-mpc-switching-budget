"""Disjoint cell sweep to recover exact lower-envelope events; original rational D2 startup model.
q = 1e6*w, homogeneous (t,u,z) gives v=u/t and q=600z/t. Ordered ties.
"""
import json,sys,time
from pathlib import Path
from fractions import Fraction as F
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'m2_datafree_r1'))
import cold as c
if not __debug__:raise RuntimeError()
def build(l,r,T,h,plants):
    region=c.cut(c.ROOT,(-l,0,600),False)
    region=c.cut(region,(r,0,-600),False)
    region=c.cut(region,(T.numerator,-T.denominator,0),False)
    cells=[region]; audit=[]
    for plant in plants:
        live=[(p,c.start(0),22) for p in cells]
        visits=0
        for k in range(h):
            nxt=[]
            for p,x,s in live:
                visits+=1
                t=c.predict(x,s,k);y=c.run_step(x,s,k,plant)
                winner=min(t,key=lambda j:(c.dot(t[j],p[0][0]),j))
                kept={j:g for j,g in t.items() if j==winner or any(c.dot(g,v)<=c.dot(t[winner],v) for v in p[0])}
                for a in kept:
                    _,d,n=c.run_step(y,a,k+1,plant)
                    if abs(d)>8*n:continue
                    u=c.project(p,kept,a)
                    if u:nxt.append((u,y,a))
            live=nxt
            if len(live)>15000:raise RuntimeError('cap')
        cells=[p for p,x,s in live]
        audit.append(dict(ell=plant,visited=visits,leaves=len(cells)))
        print(audit[-1],flush=True)
    return cells,audit
def xy(cell):return [(F(600*y,t),F(x,t)) for t,x,y in cell[0]]
def value(cell,q):
    k=q.numerator;d=q.denominator*600
    p=c.cut(cell,(-k,0,d),False)
    if p is None:return None
    p=c.cut(p,(k,0,-d),False)
    if not p:return None
    v=min(F(b,a) for a,b,t in p[0])
    closed=c.cut(p,(v.numerator,-v.denominator,0),False) is not None
    return v,not closed
def lower(parts,q):
    return min((r for i,cell in enumerate(parts) if (r:=value(cell,q)) is not None),default=None)
def sweep(parts):
    verts=[xy(cell) for cell in parts]
    Q=sorted(set(t for p in verts for t,z in p))
    lohi=[(min(q for q,v in p),max(q for q,v in p)) for p in verts]
    def low(q):
        pairs=[(r,i) for i,(l,h) in enumerate(lohi) if l<=q<=h and (r:=value(parts[i],q)) is not None]
        return min(pairs) if pairs else (None,None)
    seg=[]
    for l,r in zip(Q,Q[1:]):
        q=(l+r)/2
        val,i=low(q)
        if i is None:seg.append(None);continue
        q2=(2*l+r)/3
        v2,j=low(q2)
        assert i==j and v2[1]==val[1]
        b=(val[0]-v2[0])/(q-q2);a=val[0]-b*q
        seg.append((a,b,val[1]))
    events=[]
    for i,q in enumerate(Q):
        actual,idx=low(q)
        L=seg[i-1] if i>0 else None
        R=seg[i] if i<len(seg) else None
        def ab(line):return [line[0]+line[1]*q,line[2]] if line else None
        lt,rt=ab(L),ab(R)
        if L==R and actual and list(actual)==lt:continue
        if lt and rt and lt[0]!=rt[0]:typ='jump'
        elif lt and rt and (not actual or actual[0]!=lt[0]):typ='puncture'
        elif lt and rt and L!=R:typ='bend'
        elif lt and rt:typ='flag'
        else:typ='end'
        ent=dict(kind=typ,q=q.numerator if q.denominator==1 else str(q),at=float(q),
            actual=[str(actual[0]),not actual[1]] if actual else None,
            approx=[float(t[0]) if t else None for t in (lt,actual,rt)],
            left=[str(L[0]),str(L[1]),not L[2]] if L else None,
            right=[str(R[0]),str(R[1]),not R[2]] if R else None)
        events.append(ent)
        print(typ,ent['at'],ent['approx'],'closed' if actual and not actual[1] else 'open',flush=True)
    return dict(points=len(Q),maxsegments=max(0,len(Q)-1),events=events)
def run(l,r,T,h,plants=(7,10,13)):
    t=time.perf_counter()
    parts,audit=build(l,r,T,h,plants)
    info=sweep(parts)
    # This run advertises an untruncated lower boundary even though the tested box is finite.
    # Refuse to export if that claim is not justified by the sweep.
    assert info['events'][0]['q']==l and info['events'][-1]['q']==r
    for e in info['events']:
        assert e['actual'] and F(e['actual'][0])<T
        for k in ('left','right'):
            if k=='left' and e['q']==l or k=='right' and e['q']==r:continue
            assert e[k] and F(e[k][0])+F(e[k][1])*F(e['q'])<T
    out=dict(lo=l,hi=r,V=str(T),h=h,plants=plants,logs=audit,**info)
    print('total',info['points'],len(info['events']),time.perf_counter()-t)
    (here/f'lower_{l}_{r}_{h}.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),F(sys.argv[3]),int(sys.argv[4]))
