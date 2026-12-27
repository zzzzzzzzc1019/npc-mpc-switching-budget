"""All 18,001 held integer codes on a fixed v=.8 slice, true L=1.292 Ln.
Early failures and successes share whole prefixes, both W and E.
"""
from race import *
ceiling=18000
def blockline(mode,left,right,n=80):
    q=left
    while q<=right:
        hi=right
        def cutoff(k,c,t,m,u,tol):
            nonlocal hi
            if mode=='W':
                val=next(v for v,i,r in c if i==t)
                pairs=[(v-val,m-r) for v,i,r in c if r<m]
            else:
                best=min(c)[0]
                pairs=[(v-best,1) for v,i,r in c if r<m]
            for diff,scale in pairs:
                # All inequalities here are strictly open. If exact equality
                # is possible, stop rather than declare the adjacent code.
                h=(diff-tol-1)//(scale*u)
                if h<hi:
                    assert h>=q and (h+1)*scale*u>diff+tol
                    hi=h
        row=run(mode,n,q,1292,details=cutoff)
        yield (*row,hi)
        q=hi+1
def blockjob(t):
    folder,m,l,h=t
    path=folder/f'{m}{l}.tab'
    if path.exists():return
    rows=list(blockline(m,l,h))
    with path.with_suffix('.partial').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    path.with_suffix('.partial').replace(path)
def build(folder,workers):
    folder.mkdir(exist_ok=True,parents=True)
    tasks=[(folder,m,l,min(l+99,ceiling)) for l in range(0,ceiling+1,100) for m in 'WE']
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        for i,f in enumerate(as_completed([pool.submit(blockjob,x) for x in tasks]),1):
            f.result()
            if i%20==0:print(i,round(time.monotonic()-start),flush=True)
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow(header+['lastCode'])
    for _,m,l,h in sorted(tasks,key=lambda x:x[1:]):
        with (folder/f'{m}{l}.tab').open() as f:w.writerows(csv.reader(f))
    (here/'line.csv.gz').write_bytes(gzip.compress(out.getvalue().encode('ascii'),mtime=0))
def intervals(a):
    return sum(1 for k in a if k-1 not in a)
def check(recompute=False):
    data={'W':{},'E':{}}
    counts=dict.fromkeys(data,0)
    with gzip.open(here/'line.csv.gz','rt',encoding='ascii') as f:
        z=csv.reader(f);assert next(z)==header+['lastCode']
        for row in z:
            r=tuple(x if j in (0,5) or not x else int(x) for j,x in enumerate(row))
            assert len(r)==14
            m,n,q,e=r[:4];hi=r[-1]
            put(defaultdict(dict),r[:-1])
            a=data[m]
            assert q==len(a) and q<=hi<=ceiling and n==80 and e==1292
            if recompute:assert list(blockline(m,q,hi))==[r]
            counts[m]+=1
            for j in range(q,hi+1):a[j]=(*r[:2],j,*r[3:-1])
    if (here/'cells20.csv.gz').exists():
        overlap=0
        for r in read(here/'cells20.csv.gz'):
            if r[0] in data and r[1]==80 and r[3]==1292:
                assert r==data[r[0]][r[2]]
                overlap+=1
        print('anchor overlaps',overlap)
    for m,a in data.items():
        assert len(a)==ceiling+1
        valid={j:r for j,r in a.items() if not r[5]}
        print(m,counts[m],'evaluations',len(valid),'passed',intervals(valid),'runs')
        for radius in (0,1,5,10,20,50,100):
            # Static code error. All perturbed codes must lie inside the specified range.
            domains=[j for j in valid if all(i in valid for i in range(j-radius,j+radius+1))]
            if not domains:
                print(m,radius,'empty');continue
            for ix in (8,10):
                costs={j:(max(valid[i][ix] for i in range(j-radius,j+radius+1)),
                          max(valid[i][ix+1] for i in range(j-radius,j+radius+1))) for j in domains}
                h=min(b[1] for b in costs.values())
                leaders=[j for j,b in costs.items() if b[0]<=h]
                print(m,radius,len(domains),ix,len(leaders),leaders[:5],min(b[0] for b in costs.values()),h)
    return data
if __name__=='__main__':
    if len(sys.argv)==3:build(Path(sys.argv[1]),int(sys.argv[2]))
    check('--recompute' in sys.argv)
