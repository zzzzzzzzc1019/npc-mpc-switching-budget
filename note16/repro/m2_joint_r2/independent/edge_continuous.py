"""Independent proof, Fraction coordinates in the affine (v,q) plane.
No half-open volume tolerance. Allows degenerate cells until strict edges exclude them."""
from edge_replay import *
def ev(line,p):
    return line[0]+line[1]*p[0]+line[2]*p[1]
def cut(poly,g):
    out=[]
    lvl=[ev(g,p) for p in poly]
    if min(lvl)>=0:return poly
    if max(lvl)<0:return []
    for n,v in enumerate(lvl):
        w=lvl[n-1]
        if v*w<0:
            out.append(tuple((w*b-v*a)/(w-v) for a,b in zip(poly[n-1],poly[n])))
        if v>=0:out.append(poly[n])
    return list(dict.fromkeys(out))
def lower(l,r):
    verts=[(F(0),F(l)),(line(l),F(l)),(line(r),F(r)),(F(0),F(r))]
    cells=[(verts,(),Y,22)]
    visits=0;last=[]
    for k in range(35):
        new=[]
        for poly,strict,X,p in cells:
            visits+=1
            rows=tab(X,p,k)
            XX=next_x(X,S[p],k,7)
            for a,f in rows.items():
                z=poly;opened=list(strict)
                for b,other in rows.items():
                    if b==a:continue
                    g=sub(other,f)
                    z=cut(z,g)
                    if not z:break
                    if b<a:opened.append(g)
                if not z:continue
                # Each strict row needs a positive vertex. The vertex average then satisfies all of them.
                assert all(min(ev(c,v) for v in z)>=0 for c in strict)
                if any(all(ev(c,v)==0 for v in z) for c in opened):continue
                still=tuple(c for c in opened if any(ev(c,v)==0 for v in z))
                _,d,n=next_x(XX,S[a],k+1,7)
                if abs(d)<=8*n:new.append((z,still,XX,a))
        cells=new
        last.append(len(cells))
    assert len(cells)==0
    return dict(visits=visits,live=last)
def upper(l,r,eps,h):
    count=0;zeros=[]
    for ell in (7,10,13):
        state,actions,t=trial(line(8531)+eps/2,8531,h,ell)
        assert not t and state is None
        X=Y;p=22
        for k,a in enumerate(actions):
            rows=tab(X,p,k)
            for b,other in rows.items():
                if b==a:continue
                g=sub(other,rows[a])
                for q in (l,r):
                    assert val(line(q)+eps,q,g)>0
                    assert val(line(q),q,g)>=0
                    if val(line(q),q,g)==0:zeros.append((ell,k,a,b,q))
                count+=1
            X=next_x(X,S[p],k,ell)
            p=a
    return dict(nrows=count,lower_ties=zeros)
if __name__=='__main__':
    arr=[]
    for b in raw['bands']:
        l,r=b['q'];h=b['h']
        a=dict(h=h,q=b['q'],eps=b['eps'],lower=lower(l,r),upper=upper(l,r,F(b['eps']),h))
        print(a,flush=True)
        arr.append(a)
    (here/'edge_continuous.json').write_text(json.dumps(arr,indent=2))
