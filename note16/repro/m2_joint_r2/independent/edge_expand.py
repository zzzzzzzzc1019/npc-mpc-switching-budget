"""Permit changes of winner inside the admissible strip rather than fix the same command path."""
from edge_continuous import *
import sys
def expand(l,r,eps,h,ell):
    verts=[(line(l),F(l)),(line(r),F(r)),(line(r)+eps,F(r)),(line(l)+eps,F(l))]
    cells=[(verts,((-d0,1,-d1),),Y,22)]
    visits=0;last=[]
    for k in range(h):
        new=[]
        for poly,strict,X,p in cells:
            visits+=1
            rows=tab(X,p,k)
            XX=next_x(X,S[p],k,ell)
            # Strict domination by any one competitor at all current vertices
            t0=min(rows,key=lambda j:ev(rows[j],poly[0]))
            keep={j:g for j,g in rows.items() if j==t0 or any(ev(sub(g,rows[t0]),v)<=0 for v in poly)}
            for a,f in keep.items():
                z=poly;opened=list(strict)
                for b,other in keep.items():
                    if b==a:continue
                    g=sub(other,f)
                    z=cut(z,g)
                    if not z:break
                    if b<a:opened.append(g)
                if not z:continue
                assert all(min(ev(c,v) for v in z)>=0 for c in strict)
                if any(all(ev(c,v)==0 for v in z) for c in opened):continue
                still=tuple(c for c in opened if any(ev(c,v)==0 for v in z))
                _,d,n=next_x(XX,S[a],k+1,ell)
                if abs(d)>8*n:
                    q=sum(v[1] for v in z)/len(z);v=sum(v[0] for v in z)/len(z)
                    return dict(fail=k+2,witness=[float(q),float(v)])
                new.append((z,still,XX,a))
        cells=new
        assert cells
        last.append(len(cells))
    return dict(visits=visits,leaves=len(cells))
if __name__=='__main__':
    out=[]
    for x in sys.argv[1:]:
        l,r,h,scale=map(int,x.split(','))
        obj=dict(l=l,r=r,h=h,eps=f'1/{scale}',lower=lower(l,r),upper={})
        for ell in (7,10,13):
            z=expand(l,r,F(1,scale),h,ell)
            print(l,r,h,scale,ell,z,flush=True)
            obj['upper'][ell]=z
        out.append(obj)
    if all(all('fail' not in t for t in e['upper'].values()) for e in out):
        name='edge_expand_96.json' if sys.argv[1:]==['8000,9300,96,1000'] else 'edge_expand.json'
        (here/name).write_text(json.dumps(out,indent=2))
