"""Only reads certified leaf tables. python -B frontier.py [partial]."""
import csv,sys
from certificate import root,load,solve,inf,sqrt,windows
def cases(v):
    return [root/f'{tag}{v}_4000_7800.csv' for tag in ('v','p70_','p130_')]
def values(f):
    L,R,H,S,F=load(f)
    assert L[0]==4000 and R[-1]==7800
    return [y for l,r,y in zip(L,R,F) for _ in range(l,r+1)]
def robust(X,r):
    # Independent: insert leaves one by one in order of increasing MSE.
    # A complete run of 2r+1 feasible codes is necessary and sufficient.
    a=[0]*(len(X)+2); ans=inf;center=None
    for j in sorted(range(len(X)),key=X.__getitem__):
        if X[j]==inf:break
        w=j+1
        l=w-a[w-1];h=w+a[w+1];a[l]=a[h]=a[w]=h-l+1
        if h-l>=2*r:
            ans=X[j];break
    if ans<inf:
        k=0
        for i,z in enumerate(X):
            k=k+1 if z<=ans else 0
            if k==2*r+1:center=i-r+4000;break
        assert center is not None
    return ans,center
def choose(data,r):
    return min((val,v,c) for v,X in data.items() for val,c in [robust(X,r)])
def calc(partial):
    assert sorted(int(p.name.split('_')[0][1:]) for p in root.glob('v*_4000_7800.csv'))==list(range(30,151,5))
    nominal={};mix={};stats=[];tiers=[];full=[];anchors=[]
    # Distinct intervals must be strictly ordered, or identical due to reuse.
    bands=set()
    for v in range(30,151,5):
        files=cases(v)
        nominal[v]=values(files[0])
        if all(f.exists() for f in files):
            mix[v]=list(map(max,zip(*(values(f) for f in files))))
        elif not partial:raise FileNotFoundError(v)
        for f in files:
            if not f.exists():continue
            with f.open() as inp:
                rows=list(csv.DictReader(inp))
                bands.update((int(z['mseLo_e12']),int(z['mseHi_e12'])) for z in rows if not z['fail'])
        if v in (40,80,150):
            assert files[0].read_bytes()==(root/f'p100_{v}_4000_7800.csv').read_bytes()
            for r in [0,1,2,5,10,25,50,100,200,500]:
                tab=load(files[0])
                val,c,(a,b),_=solve(tab,r)
                t,u,(n,m),_=solve(tab,r,True)
                assert val==t==robust(nominal[v],r)[0] and a<=n and m<=b
                stats.append((v,r,sqrt(t/1e12),c,a,b,u,n,m))
            rows=[]
            for l,h in [(0,3999),(4000,7800),(7801,20000)]:
                with (root/f'v{v}_{l}_{h}.csv').open() as f:rows.extend(csv.DictReader(f))
            best=min((int(z['mseHi_e12']),int(z['left']),int(z['right']),int(z['M_sofar']),int(z['peakHi_nV'])) for z in rows if not z['fail'])
            assert all(int(z['mseLo_e12'])>best[0] or int(z['mseHi_e12'])==best[0] for z in rows if not z['fail'])
            ok=sum(int(z['right'])-int(z['left'])+1 for z in rows if not z['fail'])
            anchors.append((v,ok,*best))
        for key,table in [('T1',nominal),('three',mix)]:
            if v not in table:continue
            X=table[v];k=longest=0
            for y in X:
                k=k+1 if y<inf else 0
                longest=max(longest,k)
            val,c=robust(X,0)
            full.append((key,v,sum(y<inf for y in X),c,sqrt(val/1e12),longest,(longest-1)//2))
    a=sorted(bands)
    assert all(z[1]<w[0] for z,w in zip(a,a[1:]))
    for key,data in [('T1',nominal),('three',mix)]:
        for r in (0,1,2,5,10,25,50,100,200,500,1000):
            t,v,c=choose(data,r)
            tiers.append((key,r,v if c else None,c,sqrt(t/1e12)))
    print('slices',len(mix),'anchors',anchors)
    print(*tiers,sep='\n')
    if partial:return
    for name,header,data in [
        ('certificates','v100 radius rmse countCenter count nodes workCenter countWork nodesWork',stats),
        ('anchors','v100 eligible mseHi_e12 left right maxM peakHi_nV',anchors),
        ('slices','cases v100 eligible firstBest rmse widest maxRadius',full),
        ('frontier','cases radius v100 center rmse',tiers)]:
        with (root/(name+'.csv')).open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(data)
if __name__=='__main__':calc('partial' in sys.argv)
