"""One fixed post-repair test. No tuning or winner selection in this program."""
from near import *
import itertools
fields=hdr.copy();fields[3]='ell1e7'
def extra():
    return sorted(set(range(7000000,7010001,10))|set(range(12550005,12570000,10))|
                  set(range(12554200,12554801)))
def block_after(t):
    folder,key=t
    p=folder/str(key[0])
    if p.exists():return p
    with p.with_suffix('.part').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for a in key:
            r=run('E',80,9327,F(a,10000),stop=False)
            w.writerow([*r[:3],a,*r[4:]])
    p.with_suffix('.part').replace(p)
    return p
def compute(folder,w):
    folder.mkdir(parents=True,exist_ok=True)
    t=extra();jobs=[(folder,t[j:j+25]) for j in range(0,len(t),25)]
    start=time.monotonic()
    with ProcessPoolExecutor(w) as p:
        fs=[p.submit(block_after,j) for j in jobs]
        for j,f in enumerate(as_completed(fs),1):
            f.result()
            if j%20==0:print(j,len(fs),round(time.monotonic()-start),flush=True)
    a=io.StringIO()
    z=csv.writer(a,lineterminator='\n');z.writerow(fields)
    for f in fs:
        with f.result().open() as g:z.writerows(csv.reader(g))
    (here/'after.csv.gz').write_bytes(gzip.compress(a.getvalue().encode('ascii'),mtime=0))
def check_after():
    with gzip.open(here/'repair.csv.gz','rt') as f:
        r=csv.reader(f);next(r)
        checked={int(z[3])*10:z for z in r if not z[5]}
    with gzip.open(here/'after.csv.gz','rt') as f:
        z=csv.reader(f);assert next(z)==fields
        t=[tuple(v if j in (0,5) else int(v) for j,v in enumerate(row)) for row in z]
    assert [r[3] for r in t]==extra()
    for row in t:
        m,n,q,e,k,flag,M,d,l,h,g,y,j=row
        assert (m,n,q)==('E',80,9327) and k==3999 and l<=h<=l+1 and g<=y<=g+1 and y<=9327*10**9
        assert flag==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
        if e in checked:assert list(map(str,row[4:]))==checked[e][4:13]
    print('tested, new',len(t),sum(r[3] not in checked for r in t))
    for s in (t,[z for z in t if z[3]<10000000],[z for z in t if z[3]>10000000]):
        print('M D union',sum('M' in r[5] for r in s),sum('V' in r[5] for r in s),sum(bool(r[5]) for r in s))
        print('peaks',max((r[6],r[3]) for r in s),max((r[7]/1e9,r[3]) for r in s),max((math.sqrt(r[9]/1e12),r[3]) for r in s))
        print('first failures',[(r[3],r[5]) for r in s if r[5]][:5])
if __name__=='__main__':
    if len(sys.argv)>1:compute(Path(sys.argv[1]),int(sys.argv[2]))
    check_after()
