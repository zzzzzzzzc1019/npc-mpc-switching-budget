"""Certify winners for 3, 5, 61 and 62 sites on matched finite sets.
The held out grids contain 0.70, 0.71, ..., 1.30 and add 1.292.
The five-site set adds 1.290 and 1.292 to the three anchors.
"""
from contest import *
from collections import defaultdict
from itertools import product
three=(1300,700,1000)
five=three+(1290,1292)
# 1.290 belongs to the 61-site grid, while 1.292 is an extra test.
sixty=tuple(range(700,1301,10))
gsets={'3':three,'5':five,'61':sixty,'62':sixty+(1292,)}
def put(tab,row):
    m,n,q,e,k,fail,M,d,l,u,gl,gu,at=row
    assert m in ('W','E','P') and n in grid and 0<=q<=18000
    assert 30<=k<=3999 and fail in ('','M','V','MV')
    assert fail==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
    if fail:assert l==u==''
    else:assert k==3999 and 0<=l<=u<=l+1
    assert 0<=gl<=gu<=gl+1
    # Some initial batch files use tight 0 for the zero-price optimum.
    if gu==0:
        assert q==0 or k<3999 or gl==0
        row=(*row[:-2],1,at)
    key=(m,n,q)
    if e in tab[key]:assert tab[key][e]==row
    tab[key][e]=row
def read_raw(folder,modes,step):
    tab=defaultdict(dict)
    for path in sorted(folder.glob('*.csv')):
        if path.stem[0] not in modes:continue
        for row in read(path):
            if row[2]%step==0:put(tab,row)
    for key in product(modes,grid,range(0,18001,step)):
        for e in five:
            assert e in tab[key],(key,e)
            if tab[key][e][5]:break
    return tab
def score(block,sites):
    data=[block[e] for e in sites if e in block]
    if any(r[5] for r in data):return None
    lo=max([r[8] for r in data]+[-1])
    if len(sites)!=len(data):return lo,None
    hi=max(r[9] for r in data)
    return lo,hi
def check(tab,mode,label,step,verbose=True):
    S=gsets[label]
    values={};valid=failed=0
    for key in product([mode],grid,range(0,18001,step)):
        assert key in tab
        a=score(tab[key],S)
        if a is None:failed+=1
        else:
            values[key]=a
            if a[1] is not None:valid+=1
    if not values:
        if verbose:print(mode,label,step,'infeasible')
        return []
    hi=min(a[1] for a in values.values() if a[1] is not None)
    leaders=[k for k,a in values.items() if a[0]<=hi]
    assert all(values[k][1]==hi for k in leaders),(mode,label,leaders[:7])
    runner=min([a[0] for k,a in values.items() if k not in leaders]+[math.inf])
    assert runner>hi
    if verbose:
        print(mode,label,step,'fully checked valid cases',valid,'known failures',failed,
              'top cells',len(leaders),leaders[:6],math.sqrt(hi/1e12),'next >=',math.sqrt(runner/1e12))
    return leaders
def learn(folder,mode,step):
    tab=read_raw(folder,mode,step)
    extra=folder.parent/f'race{step}_{mode}.csv'
    if extra.exists():
        for r in read(extra):put(tab,r)
    addrows=0;started=time.monotonic()
    keys=list(product([mode],grid,range(0,18001,step)))
    for name in ('3','5'):check(tab,mode,name,step)
    with extra.open('a',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        if f.tell()==0:w.writerow(header)
        for label in ('61','62'):
            S=gsets[label]
            order=list(dict.fromkeys([710,1280,720,1270,730,1260,740,1250,750]+list(S)))
            while True:
                # Upper bound is achieved by a complete trace. Lower only rises with added cases.
                b={k:score(tab[k],S) for k in keys}
                hi=min([z[1] for z in b.values() if z and z[1]!=None]+[math.inf])
                possible=[(z[0],k) for k,z in b.items() if z and z[1] is None and z[0]<=hi]
                if not possible:break
                _,key=min(possible)
                other=min([lo for lo,k in possible if k!=key]+[hi])
                for e in order:
                    if e not in S or e in tab[key]:continue
                    row=run(*key,e)
                    put(tab,row);w.writerow(row);f.flush();addrows+=1
                    if addrows%100==0:print('added',mode,label,addrows,round(time.monotonic()-started),flush=True)
                    if row[5] or row[8]>other:break
            check(tab,mode,label,step)
    print('done',mode,addrows,flush=True)
def package(folder,step):
    tab=read_raw(folder,'EWP',step)
    for m in 'EWP':
        for row in read(folder.parent/f'race{step}_{m}.csv'):put(tab,row)
    for mode,label in product('EWP',gsets):check(tab,mode,label,step)
    pack(here/f'cells{step}.csv.gz',[tab[k][e] for k in sorted(tab) for e in sorted(tab[k])])
def verify(step):
    tab=defaultdict(dict)
    for row in read(here/f'cells{step}.csv.gz'):put(tab,row)
    for m,label in product('EWP',gsets):check(tab,m,label,step)
    return tab
if __name__=='__main__':
    if len(sys.argv)==4:
        mode=sys.argv[1];folder=Path(sys.argv[2]);step=int(sys.argv[3])
        if mode=='package':package(folder,step)
        else:learn(folder,mode,step)
    else:verify(int(sys.argv[1]) if len(sys.argv)>1 else 40)
