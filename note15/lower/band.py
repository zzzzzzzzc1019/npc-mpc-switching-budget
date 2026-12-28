"""Finite row count from physical constraints only. No measured response or seed weight."""
import sys,csv,io,math
from head import F,steps,d,projection,clip,first,base
from low import one
def collect(e,limit):
    p,k,n=one(e,limit,12000,[[(1,0,0),(1,1000000,0),(1,1000000,15264007940),(1,0,7940)]])
    assert k==limit and p
    if e==10000 and limit==80:
        assert n==136042 and len(p)==8460
        assert all(z<=3427*t+15264*v for r in p for t,v,z in r)
        assert all(z<=1140*t+20264*v for r in p for t,v,z in r)
    print('e4',e,'last',k,'visits',n,'leaves',len(p),flush=True)
    return p
def row(polys,v100):
    out=set()
    for poly in polys:
        g=[100*v-v100*t for t,v,q in poly]
        if min(g)>0 or max(g)<0:continue
        s=clip(clip(poly,-v100,100,0),v100,-100,0)
        if not s:continue
        assert all(t>0 and 100*v==v100*t for t,v,q in s)
        l=min(-((-q)//t) for t,v,q in s);h=max(q//t for t,v,q in s)
        if l<=h:out.update(range(l,h+1))
    return out
def spans(S):
    l=prev=None
    for q in sorted(S):
        if l is None or q!=prev+1:
            if l is not None:yield l,prev
            l=q
        prev=q
    if l is not None:yield l,prev
def run():
    first()
    names=['nominal','low','high']
    vlist=list(range(30,151,5))
    start=[p for _,p in projection()]
    vals={i:row(start,i) for i in vlist}
    totals=[[i,len(vals[i])] for i in vlist]
    print('first nominal:',sum(map(len,vals.values())),flush=True)
    for e in [10000,7000,13000]:
        polys=collect(e,80)
        for index,i in enumerate(vlist):
            vals[i].intersection_update(row(polys,i))
            totals[index].append(len(vals[i]))
        print('after',e,sum(map(len,vals.values())),flush=True)
    for file,header,rows in [('rows.csv',['v100','first',*names],totals),
            ('ranges.csv',['v100','qlo','qhi'],[(i,l,r) for i in vlist for l,r in spans(vals[i])])]:
        stream=io.StringIO()
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(header);w.writerows(rows)
        t=base/file
        if '--save' in sys.argv:
            with t.open('x',newline='') as s:s.write(stream.getvalue())
        else:assert t.read_text()==stream.getvalue()
if __name__=='__main__':run()
