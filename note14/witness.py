"""Dense refinement of the E3 9300 design, chosen on G62.
All electrical checks use the real plant update of the reduced model.
"""
from stress import *
def full(folder,workers):
    folder.mkdir(exist_ok=True,parents=True)
    jobs=[(folder,('E',80,9300),i) for i in range(7000,13001,50)]
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        fs=[pool.submit(chunk,t) for t in jobs]
        for i,f in enumerate(as_completed(fs),1):
            f.result()
            if i%10==0:print(i,len(fs),round(time.monotonic()-start),flush=True)
    b=io.StringIO()
    w=csv.writer(b,lineterminator='\n');w.writerow(hdr)
    for f in fs:
        with f.result().open() as tab:w.writerows(csv.reader(tab))
    (here/'witness.csv.gz').write_bytes(gzip.compress(b.getvalue().encode('ascii'),mtime=0))
def checkall():
    with gzip.open(here/'witness.csv.gz','rt') as f:
        r=csv.reader(f);assert next(r)==hdr
        t=[tuple(v if j in (0,5) else int(v) for j,v in enumerate(s)) for s in r]
    assert [row[3] for row in t]==list(range(7000,13001))
    for m,n,q,e,k,flag,M,d,l,h,g,y,j in t:
        assert (m,n,q)==('E',80,9300) and k==3999 and l<=h<=l+1 and g<=y<=g+1 and y<=9300*10**9
        assert flag==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
        assert l>231**2*10**8 or h<=231**2*10**8
    with (here/'challenge.csv').open() as f:
        r=csv.reader(f);assert next(r)==hdr
        cases=list(r);assert len(cases)==608
        for line in cases:assert list(map(str,t[int(line[3])-7000]))==line
    print(len(t),'M,V,e,hard-union,all-union',sum('M' in r[5] for r in t),
          sum('V' in r[5] for r in t),sum(r[8]>231**2*10**8 for r in t),
          sum(bool(r[5]) for r in t),sum(bool(r[5]) or r[8]>231**2*10**8 for r in t))
    print('peaks',max((r[6],r[3]) for r in t),max((r[7]/1e9,r[3]) for r in t),
          max((math.sqrt(r[9]/1e12),r[3]) for r in t),max((r[11]/1e9,r[3]) for r in t))
    print('first hard failures',[(r[3],r[5]) for r in t if r[5]][:10])
if __name__=='__main__':
    if len(sys.argv)>1:full(Path(sys.argv[1]),int(sys.argv[2]))
    checkall()
