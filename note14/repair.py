"""Smallest integer E3 repair on the union of G6001 and the local challenge.
Target = M,D; ties prefer the larger code. No current ceiling used in selection.
"""
from near import *
from collections import defaultdict
def sites():
    a=set(range(700000,1300001,100))|set(range(1255000,1257001))
    assert len(a)==7981
    return a
def priority():
    def readM(name,mult):
        with gzip.open(here/name,'rt') as f:
            return {int(t['ell1000000' if mult==1 else 'ell10000'])*mult:int(t['M_sofar'])
                    for t in csv.DictReader(f)}
    s=readM('witness.csv.gz',100);s.update(readM('near.csv.gz',1))
    assert set(s)==sites()
    return list(dict.fromkeys([1255422,1256146,1255723,1256080]+sorted(s,key=lambda e:(-s[e],e))))
def simulate(q,e):
    b=[0,18000]
    def forced(k,a,t,m,u,tol):
        z=next(x for x,j,i in a if j==t)
        base=min(a)[0]
        assert 0<tol<u
        b[0]=max(b[0],-((base-z-tol)//u))
        if m:b[1]=min(b[1],(min(x for x,j,i in a if i<m)-base-tol-1)//u)
        assert b[0]<=q<=b[1]
    r=run('E',80,q,F(e,1000),details=forced)
    return (*r[:3],e,*r[4:],*b)
def blocktest(t):
    folder,q,els=t
    rows=[]
    for e in els:
        r=simulate(q,e);rows.append(r)
        if r[5]:break
    return rows
def codes():
    yield 9300
    for r in range(1,301):
        yield 9300+r;yield 9300-r
def build_repair(folder,workers):
    folder.mkdir(exist_ok=True,parents=True)
    started=time.monotonic()
    order=priority();bad=set();proof=[]
    with ProcessPoolExecutor(workers) as pool:
        for q in codes():
            if q in bad:continue
            f=folder/str(q)
            cache={}
            if f.exists():
                with f.open() as g:
                    for r in csv.reader(g):
                        row=tuple(v if i in (0,5) or not v else int(v) for i,v in enumerate(r))
                        assert row[:3]==('E',80,q) and row[3] in sites0
                        cache[row[3]]=row
            broken=next((r for r in cache.values() if r[5]),None)
            diff=q-9300
            hot=[1255424+2*diff,1255422+diff,1256078+2*diff,1255460+3*(diff-22),
                 1255801,1255800,1255425+8*diff,1255325+3*diff,1255821+diff]
            todo=[e for e in dict.fromkeys(hot+order) if e in sites0 and e not in cache]
            with f.open('a',newline='') as g:
                w=csv.writer(g,lineterminator='\n')
                start=0
                while not broken and start<len(todo):
                    step=1 if start<3*workers else 6
                    fs=[pool.submit(blocktest,(folder,q,todo[i:i+step])) for i in
                        range(start,min(start+workers*step,len(todo)),step)]
                    for h in fs:
                        for r in h.result():
                            cache[r[3]]=r;w.writerow(r)
                            if r[5] and not broken:broken=r
                    g.flush()
                    start+=workers*step
                    if start//500!=(start-workers*step)//500:print(q,len(cache),round(time.monotonic()-started),flush=True)
            if broken:
                proof.append(broken)
                bad.update(range(broken[-2],broken[-1]+1))
                print('failed',q,broken[3],broken[-2:],len(cache),round(time.monotonic()-started),flush=True)
                order.remove(broken[3]);order.insert(0,broken[3]);continue
            assert set(cache)==set(order)
            b=io.StringIO()
            w=csv.writer(b,lineterminator='\n');w.writerow(names+['left','right'])
            w.writerows(proof);w.writerows(cache[e] for e in sorted(cache))
            (here/'repair.csv.gz').write_bytes(gzip.compress(b.getvalue().encode('ascii'),mtime=0))
            break
        else:raise RuntimeError('No feasible code in chosen search band')
def replay_success(r):
    assert simulate(r[2],r[3])==r
    return r[3]
def verifyrepair(allrows=False,workers=1):
    with gzip.open(here/'repair.csv.gz','rt') as f:
        r=csv.reader(f);assert next(r)==names+['left','right']
        rows=[tuple(v if j in (0,5) or not v else int(v) for j,v in enumerate(a)) for a in r]
    bad=set();success=[]
    for r in rows:
        m,n,q,e,k,flag,M,d,l,h,g,y,j,L,U=r
        assert e in sites0 and m=='E' and n==80 and L<=q<=U and 9000<=q<=9600
        if flag:
            assert simulate(q,e)==r and (M>1777 or d>8*10**9)
            bad.update(range(L,U+1))
        else:
            assert k==3999 and M<=1777 and d<=8*10**9 and l<=h<=l+1 and y<=9600*10**9
            assert l>231**2*10**8 or h<=231**2*10**8
            success.append(r)
    assert [r[3] for r in success]==sorted(sites0)
    q=next(v for v in codes() if v not in bad)
    assert q==9327 and set(range(9274,9327))<=bad
    assert all(r[2]==q for r in success)
    print('selected',q,abs(q-9300),'failed prefixes',len(rows)-len(success),'qualified sites',len(success))
    print('M,D,A',max((r[6],r[3]) for r in success),max((r[7]/1e9,r[3]) for r in success),
        max((math.sqrt(r[9]/1e12),r[3]) for r in success))
    print('rmse>2.31',sum(r[8]>231**2*10**8 for r in success))
    print('shared interval',max(r[-2] for r in success),min(r[-1] for r in success))
    if allrows:
        with ProcessPoolExecutor(workers) as pool:
            for j,e in enumerate(pool.map(replay_success,success,chunksize=12),1):
                assert success[j-1][3]==e
                if j%500==0:print('full check',j,flush=True)
        print('replayed',j)
sites0=sites()
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]!='--all':build_repair(Path(sys.argv[1]),int(sys.argv[2]))
    verifyrepair('--all' in sys.argv,int(sys.argv[2]) if len(sys.argv)==3 else 1)
