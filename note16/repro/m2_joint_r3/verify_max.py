"""Independent vertices in affine coordinates. Check exclusion on closed endpoints,
the entire 0.001 strip, and a first failure beyond the stated horizon.
No data from previous simulations. Requires Python 3.11+ and assertions."""
from pathlib import Path
import sys,math,csv,json
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'m2_joint_r2'/'independent'))
from edge_expand import *
if not __debug__:raise RuntimeError()
src=json.loads((root/'maximal.json').read_text())
edge=src['band']['component']
assert edge==src['germ']['component'] and edge['closed_lo'] and edge['closed_hi']
l,h=F(edge['lo_frac']),F(edge['hi_frac'])
plants=(7,10,13)
def cert(cells,ell,end,safe):
    live=[(p,g,Y,22) for p,g in cells]
    for k in range(end):
        tmp=[]
        for poly,strict,X,s in live:
            rows=tab(X,s,k);xx=next_x(X,S[s],k,ell)
            t=min(rows,key=lambda a:ev(rows[a],poly[0]))
            keep={a:f for a,f in rows.items() if a==t or any(ev(sub(f,rows[t]),p)<=0 for p in poly)}
            for a,f in keep.items():
                z=poly;gs=list(strict)
                for b,g in keep.items():
                    if a==b:continue
                    dg=sub(g,f);z=cut(z,dg)
                    if not z:break
                    if b<a:gs.append(dg)
                if not z:continue
                assert all(min(ev(g,p) for p in z)>=0 for g in strict)
                if any(all(ev(g,p)==0 for p in z) for g in gs):continue
                gg=tuple(g for g in gs if any(ev(g,p)==0 for p in z))
                _,dv,n=next_x(xx,S[a],k+1,ell)
                if abs(dv)<=8*n:tmp.append((z,gg,xx,a))
                elif safe:
                    v,q=(sum(w)/len(w) for w in zip(*z))
                    assert line(q)<v<=line(q)+F(1,1000) and l<=q<=h
                    assert trial_direct(v,q,ell,k+1)==(k+2,a,F(dv,n))
                    return dict(ell=ell,decision_count=k+1,state=k+2,action=a,q=float(q),v=float(v),
                                q_exact=str(q),v_exact=str(v),d_volts=float(F(dv,n)))
        if safe:assert tmp,"unexpected empty search tree"
        live=tmp
    if safe:return dict(ell=ell,passed=end)
    return [(z,gg) for z,gg,xx,a in live]
def trial_direct(v,q,ell,end):
    X=Y;s=22
    for k in range(end):
        a=min((val(v,q,f),a) for a,f in tab(X,s,k).items())[1]
        X=next_x(X,S[s],k,ell);s=a
        _,dv,n=next_x(X,S[s],k+1,ell)
        if abs(dv)>8*n:return k+2,a,F(dv,n)
    return None
if __name__=='__main__':
    cells=[([(F(0),l),(line(l),l),(line(h),h),(F(0),h)],())]
    out={'lower':{},'upper':[],'band_to_first_failure':[]}
    for e in plants:
        cells=cert(cells,e,35,False)
        out['lower'][e]=len(cells)
        if not cells:break
    assert not cells
    print('lower proved',out['lower'],flush=True)
    for e in plants:
        z=expand(l,h,F(1,1000),96,e)
        assert 'fail' not in z
        out['upper'].append(z)
        print(e,z,flush=True)
    u=F(1,1000)
    strip=[([(line(l),l),(line(h),h),(line(h)+u,h),(line(l)+u,l)],((-d0,1,-d1),))]
    for e in plants:
        z=cert(strip,e,180,True)
        assert z.get('passed')==180,z
        out['band_to_first_failure'].append(z)
        print({k:v for k,v in z.items() if 'exact' not in k},flush=True)
    (root/'verify_max.json').write_text(json.dumps(out,indent=1))
    with (root/'first_code.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['q','lambda_sw','p_min','lambda_v_min','p_max_certified_strip','lower_open_approx'])
        for q in range(math.ceil(l),math.floor(h)+1):
            y=line(q);p=math.floor(10**6*y)+1
            assert y<F(p,10**6)<=y+u
            w.writerow([q,'%.6f'%(q*1e-6),p,'%.6f'%(p*1e-6),math.floor(10**6*(y+u)),repr(float(y))])
