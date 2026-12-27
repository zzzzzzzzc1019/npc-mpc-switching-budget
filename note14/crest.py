"""Second scoring test, v fixed in advance at S23's v=.8.
Hard M,D screens; same last cycle, same price or cap lattice as race.py.
Three separate minimax objectives: worst single-phase peak, worst excess,
or three-phase mean-square. Compare all on the same admissibility model.
"""
from race import *
columns=header+['peakLo12','peakHi12','peakK']
modes='WEP'
keys=list(product(modes,[80],range(0,18001,20)))
def compute(key,e):
    peak=[0,0,-1]
    def observe(k,i,r,u):
        z=max(abs(v-w) for v,w in zip(i,r))
        if z-10*u>peak[0]:
            peak[0]=z-10*u;peak[2]=k
        peak[1]=max(peak[1],z+10*u)
    row=run(*key,e,observe=observe)
    a,b,k=peak
    if row[5]:return row+('','','')
    return row+(a*10**12//D,-(-(b*10**12)//D),k)
def readfile(f,tab):
    r=csv.reader(f);assert next(r)==columns
    for row in r:
        z=tuple(x if i in (0,5) or not x else int(x) for i,x in enumerate(row))
        assert len(z)==16
        m,n,q,e=z[:4]
        assert n==80 and m in modes and q%20==0 and 0<=q<=18000 and e in gsets['62']
        assert e not in tab[z[:3]]
        put(defaultdict(dict),z[:13])
        if not z[5]:
            assert 0<=z[13]<=z[14]<=z[13]+1 and 2000<=z[15]<4000
        tab[z[:3]][e]=z
def group(job):
    path,key=job
    tab=defaultdict(dict)
    if path.exists():
        with path.open() as f:readfile(f,tab)
    with path.open('a',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        if f.tell()==0:w.writerow(columns)
        for e in five:
            if e not in tab[key]:
                row=compute(key,e)
                w.writerow(row);f.flush()
            else:row=tab[key][e]
            if row[5]:break
def bounds(tab,key,sites,ix):
    a=[tab[key][e] for e in sites if e in tab[key]]
    if any(r[5] for r in a):return None
    return max(r[ix] for r in a),max(r[ix+1] for r in a) if len(a)==len(sites) else None
def ranks(tab,m,sites,ix,report):
    b={k:bounds(tab,k,sites,ix) for k in keys if k[0]==m}
    b={k:v for k,v in b.items() if v is not None}
    hi=min([v[1] for v in b.values() if v[1] is not None]+[math.inf])
    pending=[(v[0],k) for k,v in b.items() if v[1] is None and v[0]<=hi]
    if pending:
        assert not report
        return min(pending)[1]
    leaders=[k for k,v in b.items() if v[0]<=hi]
    other=min([v[0] for k,v in b.items() if k not in leaders]+[math.inf])
    assert leaders and other>hi
    if report:print(m,len(sites),ix,'leader codes',len(leaders),[k[2] for k in leaders[:8]],
                    'opt [lo,hi]',min(b[k][0] for k in leaders),hi,'others >=',other)
def checks(tab):
    for key in keys:
        for e in five:
            assert e in tab[key]
            if tab[key][e][5]:break
    for m,S,ix in product(modes,(five,gsets['62']),(8,10,13)):ranks(tab,m,S,ix,True)
def full(folder,workers):
    folder.mkdir(parents=True,exist_ok=True)
    jobs=[(folder/(k[0]+str(k[2])+'.csv'),k) for k in keys]
    start=time.monotonic()
    with ProcessPoolExecutor(workers) as p:
        for j,f in enumerate(as_completed([p.submit(group,t) for t in jobs])):
            f.result()
            if j%200==0:print(j,len(jobs),round(time.monotonic()-start),flush=True)
    tab=defaultdict(dict)
    for path,_ in jobs:
        with path.open() as f:readfile(f,tab)
    path=folder/'extra.csv'
    if path.exists():
        with path.open() as f:readfile(f,tab)
    with path.open('a',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        if f.tell()==0:w.writerow(columns)
        j=0
        for m,ix in product(modes,(8,10,13)):
            s=gsets['62']
            while (key:=ranks(tab,m,s,ix,False)):
                e=next(e for e in list(dict.fromkeys([710,1280,720,1270,730,1260,740,1250,750]+list(s))) if e not in tab[key])
                row=compute(key,e)
                tab[key][e]=row;w.writerow(row);f.flush()
                j+=1
                if j%250==0:print('extra',m,ix,j,round(time.monotonic()-start),flush=True)
    checks(tab)
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n');w.writerow(columns)
    w.writerows(tab[k][e] for k in keys for e in sorted(tab[k]))
    (here/'crest.csv.gz').write_bytes(gzip.compress(out.getvalue().encode('ascii'),mtime=0))
def verifycrest():
    tab=defaultdict(dict)
    with gzip.open(here/'crest.csv.gz','rt',encoding='ascii') as f:readfile(f,tab)
    checks(tab)
    if (here/'cells20.csv.gz').exists():
        overlap=0
        for r in read(here/'cells20.csv.gz'):
            if r[1]==80 and r[3] in tab[r[:3]]:
                assert r==tab[r[:3]][r[3]][:13]
                overlap+=1
        print('common traces checked',overlap)
    return tab
if __name__=='__main__':
    if len(sys.argv)==3:full(Path(sys.argv[1]),int(sys.argv[2]))
    else:verifycrest()
