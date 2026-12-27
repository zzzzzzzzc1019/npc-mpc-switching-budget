"""Extend the pre-existing v=.80 one-site slice to all 25 v levels.
No extrapolation to untested inductances. Run from this directory or by path.
"""
from line import *
from collections import deque
def part(t):
    folder,n,m,l,h=t
    out=folder/f'{n}_{m}_{l}.tab'
    if out.exists():return out
    with out.with_suffix('.part').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(blockline(m,l,h,n))
    out.with_suffix('.part').replace(out)
    return out
def build_slice(folder,workers,offset=0,step=1):
    folder.mkdir(parents=True,exist_ok=True)
    # Alternate lower and higher weights for early diagnostics.
    order=sorted(set(grid)-{80},key=lambda n:abs(n-80))
    keys=[(folder,n,m,l,min(l+499,ceiling)) for n in order
           for l in range(0,18001,500) for m in 'WE']
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        tasks=[p.submit(part,k) for k in keys[offset::step]]
        for i,f in enumerate(as_completed(tasks),1):
            f.result()
            if i%25==0:print(i,len(tasks),round(time.monotonic()-start),flush=True)
    if step==1:package_slice(folder)
def package_slice(folder):
    b=io.StringIO();w=csv.writer(b,lineterminator='\n')
    w.writerow(header+['lastCode'])
    with gzip.open(here/'line.csv.gz','rt') as f:
        z=csv.reader(f);next(z);w.writerows(z)
    for n in grid:
        if n==80:continue
        for m in 'WE':
            for l in range(0,18001,500):
                with (folder/f'{n}_{m}_{l}.tab').open() as f:w.writerows(csv.reader(f))
    (here/'slice2.csv.gz').write_bytes(gzip.compress(b.getvalue().encode('ascii'),mtime=0))
def maxarray(a,r):
    stack=deque();scores={}
    for j,v in enumerate(a):
        if v is None:
            stack.clear();continue
        if stack and stack[0]<j-2*r:stack.popleft()
        while stack and a[stack[-1]]<=v:stack.pop()
        stack.append(j)
        if j>=2*r:scores[j-r]=a[stack[0]]
    return scores
def evalblock(tab,r,ix=8,exact=False):
    valid=0;hi=math.inf;leaders=[];runct=0
    for n,group in sorted(tab.items()):
        ok=0;vals=[];upper=[]
        for rec in group:
            if rec[5]:
                ok=0;vals.append(None);upper.append(None)
            else:
                ok+=1;valid+=int(ok>2*r);runct+=int(ok==2*r+1)
                vals.append(rec[ix]);upper.append(rec[ix+1])
        lo=maxarray(vals,r);up=maxarray(upper,r)
        seq=0
        for j,v in enumerate(vals):
            seq=0 if v is None else seq+1
            if seq>=2*r+1:
                k=j-r
                if up[k]<hi:
                    hi=up[k];leaders=[x for x in leaders if x[0]<=hi]
                if lo[k]<=hi:leaders.append((lo[k],n,k))
    assert leaders
    if exact:
        for l,n,k in leaders:
            assert all(not x[5] for x in tab[n][k-r:k+r+1])
            assert max(x[ix] for x in tab[n][k-r:k+r+1])==l
    return valid,runct,hi,leaders
def loadcells():
    table={m:{n:[] for n in grid} for m in 'WE'}
    count=Counter2()
    with gzip.open(here/'slice2.csv.gz','rt',encoding='ascii') as f:
        z=csv.reader(f);assert next(z)==header+['lastCode']
        for row in z:
            r=tuple(x if j in (0,5) or not x else int(x) for j,x in enumerate(row))
            assert len(r)==14
            m,n,q,e=r[:4];hi=r[-1]
            put(defaultdict(dict),r[:-1])
            a=table[m][n]
            assert q==len(a) and q<=hi<=18000 and e==1292
            count[m]+=1
            a.extend([r]*(hi-q+1))
    assert all(len(a)==18001 for t in table.values() for a in t.values())
    print('prefix evaluations',dict(count))
    return table
def Counter2():return defaultdict(int)
def verify_slice():
    t=loadcells()
    if (here/'cells20.csv.gz').exists():
        hits=0
        for rec in read(here/'cells20.csv.gz'):
            m,n,q,e=rec[:4]
            if e==1292 and m in 'WE':
                v=t[m][n][q];assert (*v[:2],q,*v[3:-1])==rec
                hits+=1
        print('overlap',hits)
    for m,tab in t.items():
        for r in (0,1,5,10,20,50,100):
            v,c,h,leaders=evalblock(tab,r,8,True)
            print(m,r,v,c,math.sqrt(h/10**12),len(leaders),[s[1:] for s in leaders[:4]])
if __name__=='__main__':
    if len(sys.argv)>2:
        build_slice(Path(sys.argv[1]),*map(int,sys.argv[2:]))
        if len(sys.argv)<=3:verify_slice()
    else:
        if len(sys.argv)==2:package_slice(Path(sys.argv[1]))
        verify_slice()
