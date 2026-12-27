"""A causal comparison. Switch only when the price winner busts the live window.
W unfiltered, T minimum extra predicted base cost, H screen then weight, Z hold.
This is an offline reduced feedback experiment. It is NOT controller firmware.
"""
from contest import *
from collections import Counter
designs=((45,4888),(55,6288),(80,6811),(80,6822),(90,7054),(105,7521),(105,7423),(105,7339))
q4=(7318,7424,7503,7538,12794,12851,12978)
def plan():
    return [(n,q,e) for n,q in designs for e in
            sorted(set(range(7000,13001,10 if n in (80,90,105) else 100))|set(q4)|{12920})]
def evaluate(n,q,e):
    result=[]
    for method in 'WTHZ':
        hits=[]
        def guard(k,scored,rem,s,m,val,unit,tol):
            if rem<0:raise AssertionError('bad budget history')
            if m<=rem:return s,m,val
            avail=[(c,t,j) for c,t,j in scored if j<=rem]
            assert any(j==0 for c,t,j in avail)
            # Centered ideal model: common-mode zero vectors have identical
            # X,Y (the three currents sum to zero). Select the least m, then ID.
            if method=='T':
                near=[(r,i,c) for c,i,r in avail if c<=min(avail)[0]+tol]
                if len(near)>1:
                    assert all(i in (0,13,26) for r,i,c in near)
                j,t,best=min(near)
            elif method=='H':
                t,j,best=pick(avail,'W',q,unit,tol)
            else:
                assert method=='Z'
                (best,t,j),=[z for z in avail if z[2]==0]
            assert j<=rem
            hits.append((k,m,j))
            return t,j,best
        if method!='W' and result[0][4]<=1777:
            # No intervention on this entire price trajectory. Induction gives identical commands.
            result.append([n,q,e,method]+result[0][4:]);continue
        row=run('W',n,q,F(e,10),stop=False,guard=None if method=='W' else guard)
        _,_,_,_,k,fail,M,peak,lo,hi,gl,gu,at=row
        assert k==3999 and (method=='W' or M<=1777)
        result.append([n,q,e,method,M,peak,lo,hi,len(hits),hits[0][0] if hits else -1,gl,gu])
    return result
head='n q ellE4 policy M peakHi_nV lo12 hi12 nTriggered firstK gLo9 gHi9'.split()
def batch(folder,workers):
    folder.mkdir(parents=True,exist_ok=True)
    def jobset():
        for job in plan():
            if not (folder/('%d_%d_%d.row'%job)).exists():yield job
    todo=list(jobset());t=time.monotonic()
    with ProcessPoolExecutor(workers) as pool:
        tasks={pool.submit(evaluate,*j):j for j in todo}
        for i,f in enumerate(as_completed(tasks),1):
            out=folder/('%d_%d_%d.row'%tasks[f])
            rows=f.result()
            with out.with_suffix('.part').open('w',newline='') as fh:
                csv.writer(fh,lineterminator='\n').writerows(rows)
            out.with_suffix('.part').replace(out)
            if i%200==0:print('Progress',i,len(tasks),round(time.monotonic()-t),flush=True)
    tab=io.StringIO()
    w=csv.writer(tab,lineterminator='\n')
    w.writerow(head)
    for job in plan():
        with (folder/('%d_%d_%d.row'%job)).open() as f:
            w.writerows(csv.reader(f))
    (here/'reserve.csv.gz').write_bytes(gzip.compress(tab.getvalue().encode('ascii'),mtime=0))
def report():
    with gzip.open(here/'reserve.csv.gz','rt',encoding='ascii') as f:
        c=csv.reader(f);assert next(c)==head
        rows=[tuple(x if j==3 else int(x) for j,x in enumerate(r)) for r in c]
    assert [z[:4] for z in rows]==[(*j,m) for j in plan() for m in 'WTHZ']
    for i in range(0,len(rows),4):
        w,*branches=rows[i:i+4]
        assert all(z[4]<=1777 and z[6]<=z[7]<=z[6]+1 for z in branches)
        if w[4]<=1777:assert all(z[4:]==w[4:] for z in branches)
        else:assert len({z[9] for z in branches})==1 and all(z[8]>0 for z in branches)
    for n,q in designs:
        print(n,q)
        for m in 'WTHZ':
            data=[r for r in rows if (r[0],r[1],r[3])==(n,q,m)]
            print(m,len(data),'bad M,D,union',sum(r[4]>1777 for r in data),
                  sum(r[5]>8*10**9 for r in data),sum(r[4]>1777 or r[5]>8*10**9 for r in data),
                  'max M,D,e',max(r[4] for r in data),max(r[5] for r in data)/1e9,
                  round(math.sqrt(max(r[7] for r in data)/1e12),6))
if __name__=='__main__':
    if len(sys.argv)>1:batch(Path(sys.argv[1]),int(sys.argv[2]))
    report()
