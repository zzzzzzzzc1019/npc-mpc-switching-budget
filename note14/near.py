"""Post hoc challenge around the highest M region, step 1e-6.
The selection of this region is data dependent. No sampling probability.
"""
from stress import *
names=hdr.copy();names[3]='ell1000000'
def batch(args):
    folder,a=args
    p=folder/str(a)
    if p.exists():return p
    with p.with_suffix('.part').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        for i in range(a,min(a+25,1257001)):
            r=run('E',80,9300,F(i,1000),stop=False)
            out.writerow((*r[:3],i,*r[4:]))
    p.with_suffix('.part').replace(p)
    return p
def build_local(folder,workers):
    folder.mkdir(exist_ok=True,parents=True)
    tasks=[(folder,a) for a in range(1255000,1257001,25)]
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        fs=[p.submit(batch,t) for t in tasks]
        for j,f in enumerate(as_completed(fs),1):
            f.result()
            if j%10==0:print(j,len(tasks),round(time.monotonic()-start),flush=True)
    b=io.StringIO()
    w=csv.writer(b,lineterminator='\n');w.writerow(names)
    for f in fs:
        with f.result().open() as tab:w.writerows(csv.reader(tab))
    (here/'near.csv.gz').write_bytes(gzip.compress(b.getvalue().encode('ascii'),mtime=0))
def verify_local():
    with gzip.open(here/'witness.csv.gz','rt') as f:
        r=csv.reader(f);assert next(r)==hdr
        coarse={int(s[3])*100:s for s in r}
    with gzip.open(here/'near.csv.gz','rt') as f:
        r=csv.reader(f);assert next(r)==names
        t=[tuple(v if j in (0,5) else int(v) for j,v in enumerate(s)) for s in r]
    assert [r[3] for r in t]==list(range(1255000,1257001))
    for row in t:
        m,n,q,e,k,flag,M,d,l,h,g,y,j=row
        assert (m,n,q)==('E',80,9300) and k==3999 and l<=h<=l+1 and g<=y<=g+1 and y<=9300*10**9
        assert flag==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
        if e%100==0:assert list(map(str,row[4:]))==coarse[e][4:]
    print(len(t),'M,V,union',sum('M' in r[5] for r in t),sum('V' in r[5] for r in t),sum(bool(r[5]) for r in t))
    print('peaks',max((r[6],r[3]) for r in t),max((r[7]/1e9,r[3]) for r in t),
          max((math.sqrt(r[9]/1e12),r[3]) for r in t))
    print('first violations',[(r[3],r[6]) for r in t if r[5]][:10])
if __name__=='__main__':
    if len(sys.argv)>1:build_local(Path(sys.argv[1]),int(sys.argv[2]))
    verify_local()
