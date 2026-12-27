"""Evaluate each G62 winner on all G6001 inductance values, without retuning.
Each job retains the final peak on failures as well. No raw measurements.
"""
from race import *
hdr=header.copy()
hdr[3]='ell10000'
def participants(step):
    tab=defaultdict(dict)
    for r in read(here/f'cells{step}.csv.gz'):put(tab,r)
    return [k for m in 'WEP' for k in check(tab,m,'62',step,False)]
def chunk(t):
    folder,key,first=t
    out=folder/('%s_%d_%d_%d.tab'%(*key,first))
    if out.exists():return out
    with out.with_suffix('.part').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for e in range(first,min(first+50,13001)):
            row=run(*key,F(e,10),stop=False)
            w.writerow((*row[:3],e,*row[4:]))
    out.with_suffix('.part').replace(out)
    return out
def build(folder,workers,steps):
    folder.mkdir(parents=True,exist_ok=True)
    entrants=list(dict.fromkeys(k for n in steps for k in participants(n)))
    jobs=[(folder,key,i) for i in range(7000,13001,50) for key in entrants]
    print('fixed finalists',entrants,flush=True)
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        fut=[p.submit(chunk,t) for t in jobs]
        for i,f in enumerate(as_completed(fut),1):
            f.result()
            if i%20==0:print('progress',i,len(fut),round(time.monotonic()-start),flush=True)
    b=io.StringIO();w=csv.writer(b,lineterminator='\n')
    w.writerow(hdr)
    for f in fut:
        with f.result().open() as s:w.writerows(csv.reader(s))
    (here/'stress.csv.gz').write_bytes(gzip.compress(b.getvalue().encode('ascii'),mtime=0))
def verify_stress(steps):
    expected=set(k for s in steps for k in participants(s))
    a=defaultdict(dict)
    with gzip.open(here/'stress.csv.gz','rt',encoding='ascii') as f:
        r=csv.reader(f)
        assert next(r)==hdr
        for line in r:
            row=tuple(t if j in (0,5) else int(t) for j,t in enumerate(line))
            m,n,q,e,k,flag,M,d,l,h,g,y,j=row
            assert k==3999 and l<=h<=l+1 and g<=y<=g+1
            assert flag==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
            assert e not in a[row[:3]]
            a[row[:3]][e]=row
    assert set(a)==expected
    for key,x in sorted(a.items()):
        assert set(x)==set(range(7000,13001))
        for e in gsets['62']:assert not x[10*e][5]
        v=max(x,key=lambda z:x[z][7])
        w=max(x,key=lambda z:x[z][6])
        l=max(x,key=lambda z:x[z][9])
        print(key,'failures M,D,union',sum('M' in r[5] for r in x.values()),sum('V' in r[5] for r in x.values()),
              sum(bool(r[5]) for r in x.values()),'worst M,D,A @ ell*1e4',x[w][6],w,x[v][7]/1e9,v,math.sqrt(x[l][9]/1e12),l)
    for step in steps:
        for r in read(here/f'cells{step}.csv.gz'):
            if r[:3] in a and not r[5]:
                z=a[r[:3]][r[3]*10];assert z[4:]==r[4:]
    return a
if __name__=='__main__':
    if len(sys.argv)>=3:
        steps=list(map(int,sys.argv[3:])) or [40,20]
        build(Path(sys.argv[1]),int(sys.argv[2]),steps)
    else:steps=[40,20]
    verify_stress(steps)
