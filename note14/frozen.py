"""Verify the published four-bin differences and the ordering of the loss optima.
No waveforms, reference vectors, MAT files, or third-party modules required.
"""
import sys,math,csv,gzip,itertools,io,time
from pathlib import Path
from loss import D,bounds,eval_rows,cols,maximum
here=Path(__file__).resolve().parent
labels='id n code0 maxM origPeak firstCheaper unsupOrig'.split()+cols+' kE kAdapt kInt kReal'.split()
def analyze(name,rows):
    assert len(rows)==4000
    G=[r[3:] for r in rows]
    n=rows[0][0]
    a=[];ub=[];blocked=0;changes=0;peak=0
    for k,(v,u,m,*g) in enumerate(rows):
        assert len(g)==4 and n==v and 0<=m<=3 and min(g)==0
        if name[0]=='E':
            assert m==next(i for i in range(4) if g[i]<u*D)
            assert all(g[i]>u*D for i in range(m))
            outer,inner,dig=bounds(g)
            if m not in outer:blocked+=1
            else:assert m in inner
        else:
            assert all(g[m]+m*u*D+1<g[j]+j*u*D for j in range(4) if j!=m)
        a.append(m);peak=max(peak,g[m])
        if m:ub.append(min(g[:m]))
    z=eval_rows(G)
    # Four optimal bottlenecks. A unique entry in the quantization cell
    # implies that equal enclosing cell indexes identify the same exact loss.
    flat=[x for g in G for x in g]
    assert z[2]==z[3]==z[4] and z[12]==z[13],(name,z)
    assert all(flat.count(z[t])==1 for t in (0,2,7,12))
    return [name,n,rows[0][1],maximum(a),peak,min(ub),blocked,*z,
            *(flat.index(z[t])//4 for t in (0,2,7,12))]
def build(fn):
    with gzip.open(here/(fn+'.csv.gz'),'rt',encoding='ascii') as f:
        r=csv.reader(f)
        assert next(r)=='id v100 price_or_cap m g0 g1 g2 g3'.split()
        for name,batch in itertools.groupby(r,lambda t:t[0]):
            yield analyze(name,[tuple(map(int,t[1:])) for t in batch])
def reproduce(fn,make=False):
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n');w.writerow(labels)
    results=[]
    for entry in build(fn):
        w.writerow(entry);results.append(dict(zip(labels,entry)))
    assert len(results)==len(set(z['id'] for z in results))==(58 if fn=='original' else 33)
    data=s.getvalue().encode('ascii')
    dest=here/(fn+'_stats.csv')
    if make:dest.write_bytes(data)
    else:assert dest.read_bytes()==data
    for a in ('realLo','wRealLo','priceFloor'):
        rr=[(z[a]/z['epsFloor'],z['id']) for z in results]
        print(fn,a,'ratio to E',min(rr),max(rr),'strict',sum(z[a]>z['epsFloor']+1 for z in results))
    for a,b in [('priceFloor','wRealLo'),('origPeak','firstCheaper')]:
        print(fn,a,'>',b,sum(z[a]>z[b]+1 for z in results))
    print(fn,'verified',len(results),'tables')
if __name__=='__main__':
    names=[z for z in sys.argv[1:] if z!='--build'] or ['original','confirmation']
    for name in names:
        assert name in ('original','confirmation')
        reproduce(name,'--build' in sys.argv)
