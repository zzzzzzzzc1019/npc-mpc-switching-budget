"""Finite comparison of two static feedback families. Requires notes 6,11,12.
Run Python without -O. Codes use the SAME one-turn-on base-score unit.
Partial failures give lower bounds only. No MATLAB recording is needed.
"""
from pathlib import Path
import sys,math,csv,gzip,io,time,os,ctypes
from concurrent.futures import ProcessPoolExecutor,as_completed
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'note12'))
from physical import advance,allow,X,H,A,ON,P,D,plant,grow,sources,F
if not __debug__:raise RuntimeError('Assertions required')
if os.name=='nt':ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
grid=tuple(range(30,151,5))
prices=tuple(range(0,18001,40))
def pick(scores,mode,q,unit,tol):
    # scores = (600*(100*X+n*Y), action, m) in fixed point.
    if mode=='W':
        val,t,m=min((z+m*q*unit,t,m) for z,t,m in scores)
        assert all(z+n*q*unit>val+tol for z,j,n in scores if j!=t)
        return t,m,val-m*q*unit
    assert mode in ('E','P')
    best=min(z for z,t,m in scores)
    # No ambiguous inclusion at the tolerance boundary, even for skipped actions.
    bound=best+q*unit
    if q:
        assert all(abs(z-bound)>tol for z,t,m in scores)
    m,val,t=min((m,z,t) for z,t,m in scores if z<=bound)
    if mode=='P' and m and q:
        bins=[min((z,t) for z,t,j in scores if j==r) for r in range(4)]
        for r in range(m,4):
            z,i=bins[r]
            if z>bound:continue
            lower=max([0]+[(z-bins[j][0])*(6//(j-r)) for j in range(r+1,4)])
            upper=min((bins[j][0]-z)*(6//(r-j)) for j in range(r))
            assert abs(upper-lower)>12*tol
            if upper>lower:
                m,val,t=r,z,i
                break
        else:raise AssertionError('base minimizer must be supported')
    assert all(z>val+tol for z,j,n in scores if j!=t and (n==m or not q))
    return t,m,val
def run(mode,n,q,e,details=None,stop=True,guard=None,observe=None,voltage=None):
    # e in per mille. Predictor remains nominal.
    assert 700<=e<=1300 and 0<n<=150 and q>=0
    ell=F(e,10)
    x,h,s=X,H,A
    hist=ON.copy();b=1
    peak=max(abs(plant(x,h,s,sources()[0][0],ell)[1])+10*grow(1),int(P*D)+1)
    assert peak<=8*D
    unit=100*D*D;idx=-1;pl=pu=0
    w=sum(hist);M=ss=er=0
    for k,(now,ne,r,_) in enumerate(sources(),30):
        px,ph=advance(x,h,s,now)
        x,h=plant(x,h,s,now,ell)
        b=grow(b);u=grow(b)
        assert 10*u<D
        scored=[]
        for j,m in allow[s]:
            i,d=advance(px,ph,j,ne)
            l=i[0]-r[0];a=i[1]-r[1];c=i[2]-r[2]
            assert max(abs(l),abs(a),abs(c),abs(d))<10**5*D
            z=600*(100*(l*l+a*a+c*c)+n*d*d)
            scored.append((z,j,m))
            if voltage is not None:voltage(d,u)
        tol=2*600*100*5000000*u*D
        s,m,val=pick(scored,mode,q,unit,tol)
        if guard is not None:
            rem=1777-w+(hist[k-2000] if k>=2000 else 0)
            s,m,val=guard(k,scored,rem,s,m,val,unit,tol)
        if details is not None:details(k,scored,s,m,unit,tol)
        regret=val-min(scored)[0]
        if guard is None:assert regret<=q*unit*(3 if mode=='W' else 1)
        if regret-tol>pl:pl=regret-tol;idx=k
        pu=max(pu,regret+tol)
        w+=m-(hist[k-2000] if k>=2000 else 0)
        M=max(M,w);hist.append(m)
        ii,d=plant(x,h,s,ne,ell)
        peak=max(peak,abs(d)+10*u)
        assert abs(d)+10*u<=8*D or abs(d)-10*u>8*D
        fail=('M' if M>1777 else '')+('V' if peak>8*D else '')
        if fail and stop:break
        if k>=2000:
            assert max(abs(t-y) for t,y in zip(ii,r))<10**5*D
            if observe is not None:observe(k,ii,r,u)
            ss+=sum((t-y)**2 for t,y in zip(ii,r));er+=5000000*u*D
    un=6000*D**2//10**12
    return (mode,n,q,e,k,fail,M,-(-(peak*10**9)//D),
            (ss-er)//un if not fail or not stop else '',-(-(ss+er)//un) if not fail or not stop else '',
            pl*10**9//unit,-(-(pu*10**9)//unit),idx)
header='mode v100 code ell1000 last fail M_sofar Dhi_nV mseLo_e12 mseHi_e12 gLo_e9 gHi_e9 gK'.split()
def read(path):
    with (gzip.open(path,'rt',encoding='ascii') if path.suffix=='.gz' else path.open()) as f:
        z=csv.reader(f);assert next(z)==header
        for row in z:
            assert len(row)==len(header)
            yield tuple(x if j in (0,5) or not x else int(x) for j,x in enumerate(row))
def pack(path,rows):
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n');w.writerow(header);w.writerows(rows)
    path.write_bytes(gzip.compress(s.getvalue().encode('ascii'),mtime=0))
def block(args):
    folder,mode,n,left,right,step=args
    path=folder/f'{mode}{n}_{left}_{right}_{step}.csv'
    cache={r[:4]:r for r in read(path)} if path.exists() else {}
    with path.open('a',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        if f.tell()==0:w.writerow(header)
        for q in range(left,right+1,step):
            for e in (1300,700,1000,1290,1292):
                row=cache.get((mode,n,q,e))
                if row is None:
                    row=run(mode,n,q,e)
                    w.writerow(row);f.flush()
                if row[5]:break
    return path
def jobs(folder,workers,step=40,offset=0,modes='EW'):
    folder.mkdir(exist_ok=True,parents=True)
    order=[90,105,80,45,55,40,150]+[i for i in grid if i not in (90,105,80,45,55,40,150)]
    task=[(folder,m,n,offset,18000,step) for n in order for m in modes]
    t0=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        for i,f in enumerate(as_completed([p.submit(block,t) for t in task]),1):
            path=f.result()
            print(i,path.name,len(list(read(path))),round(time.monotonic()-t0),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:jobs(Path(sys.argv[1]).resolve(),*map(int,sys.argv[2:5]),*sys.argv[5:])
    else:
        for m in ('W','E'):
            for q in (0,7040,9000,18000):print(run(m,90,q,1300))
