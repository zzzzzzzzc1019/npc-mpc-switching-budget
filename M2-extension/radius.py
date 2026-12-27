"""Verify retained-grid optimality on a union of continuous neighbourhoods.
Quick mode reads proof leaf summaries and replays the two critical guards.
--replay start stride regenerates the selected rows. No MATLAB required.
"""
from band import F,Q,ceil,restrict,head,cover,here,csv,sys,Path,delta
from roots import root,cases
from tiers import report
from collections import defaultdict
import io,gzip
if not __debug__:raise RuntimeError('Enable assertions')

def unit_checks():
    # A continuous point between two integer ticks must not be discarded.
    A=((0,0),(0,0),0,1,0)
    for b in (-2*Q,2*Q):
        B=((1,1),(b,b),0,2,0)
        assert restrict(A,B,-1,1)==(-1,1)
    n=0
    for c in range(4):
        for a in range(-6,8):
            for b in range(-7,8):
                for r in (0,1,4):
                    c1=c*Q*Q
                    g=((a,a+1),(b*Q,(b+r)*Q),c1,2,0)
                    left,right=restrict(A,g,-3,2)
                    for u in range(-21,15):
                        # upper guard in units 1/49, z=u/7
                        if (a+1)*49+max(b*u,(b+r)*u)*7+c*u*u>=0:
                            assert left*7<=u<=right*7
                        n+=1
    print('guard evaluations',n)

def parse(f,field):
    rows=csv.reader(f)
    assert next(rows)==[field,*head[1:]]
    return [tuple(int(v) if i!=3 else v for i,v in enumerate(row)) for row in rows]

def save(name,rows):
    w=io.StringIO()
    c=csv.writer(w,lineterminator='\n')
    c.writerow(['ellE4',*head[1:]])
    c.writerows(sorted(rows))
    f=here/name
    raw=w.getvalue().encode('ascii')
    if f.exists():assert gzip.decompress(f.read_bytes())==raw
    else:f.write_bytes(gzip.compress(raw,mtime=0))

def pack(short,folder):
    with short.open(encoding='utf-8-sig') as f:
        coarse=[(10*z[0],*z[1:]) for z in parse(f,'j')]
    fine=[]
    for f in folder.glob('rows_*.csv'):
        with f.open(encoding='ascii') as stream:
            fine+=parse(stream,'ellE4')
    for label,step,Z in [(601,10,coarse),(6001,1,fine)]:
        assert len(set(Z))==len(Z) and set(z[0] for z in Z)==set(range(7000,13001,step))
        save(f'cover{label}.csv.gz',Z)
def at(e,label,q=None):
    v,original,_,_,_,_,_,width=cases[int(label==6001)]
    return [(e,*z[1:]) for z in cover(F(e,10),original if q is None else q,v100=v,radius=width)]

def check(label,start=None,stride=None):
    idx=int(label==6001);step=1 if idx else 10
    v,q,focus,pivot,t,j,side,width=cases[idx]
    runner=7339 if idx else 7051
    rank=report(label,step,0 if idx else 12,2)[0]
    assert rank[6]==f'{v}/{q}' and rank[10]==f'{v}/{runner}'
    floor=rank[8]-1
    assert rank[4]<floor and width<F(step,20000)
    bins=defaultdict(list)
    with gzip.open(here/f'cover{label}.csv.gz','rt') as f:
        for z in parse(f,'ellE4'):bins[z[0]].append(z)
    assert set(bins)==set(range(7000,13001,step))
    ok=[];losing=[]
    for e,Z in sorted(bins.items()):
        assert len(Z)==len(set(Z))
        center=F(e,10000)
        left=((center/min(F(13,10),center+width)-1)*Q)//1
        right=-((1-center/max(F(7,10),center-width))*Q//1)
        x=left
        for z in sorted(Z,key=lambda z:z[4]):
            a,code,forks,path,l,r,M,d,lo,hi=z
            assert a==e and code==q and 0<=lo<=hi and left<=l<=r<=right
            assert l<=x and 0<=M<=1777 and 0<=d<=8*10**9
            x=max(x,r)
            if e==focus and path==f'{pivot}:{j}':
                assert forks==1 and lo>rank[8]
                losing.append(z)
            else:
                assert hi<floor,(label,e,z,floor)
                ok.append(z)
        assert x==right
    assert len(losing)==1 and len(bins[focus])==2
    assert {(z[2],z[3]) for z in bins[focus]}=={(1,f'{pivot}:{t}'),(1,f'{pivot}:{j}')}
    if start is not None:
        assert 0<=start<stride
        for n,(e,Z) in enumerate(sorted(bins.items())):
            if n%stride==start:
                assert sorted(at(e,label))==sorted(Z)
                if n%(25*stride)==start:print('replayed',label,e,flush=True)
        return
    # Re-evaluate all continuations of the affected winner and runner-up.
    assert sorted(at(focus,label))==sorted(bins[focus])
    challenger=at(focus,label,runner)
    assert all(z[6]<=1777 and z[7]<=8*10**9 and z[-1]<floor for z in challenger)
    assert root(*cases[idx])==[(662201275585,662201275586,'closed'),(941950359765,941950359766,'open')][idx]
    print(label,'verified conditional on inherited ranks and cover files')
    print('outer leaves, multi-leaf centres, max leaves',len(ok)+1,sum(len(z)>1 for z in bins.values()),max(map(len,bins.values())))
    print('M upper, D upper nV, safe MSE upper, strict rank gap',max(z[6] for z in ok),max(z[7] for z in ok),max(z[-1] for z in ok),floor-max(z[-1] for z in ok))
    print('pivot wrong side',losing[0],'runner',challenger)

if __name__=='__main__':
    unit_checks()
    if len(sys.argv)==1:
        check(601);check(6001)
    elif sys.argv[1]=='--pack':
        pack(Path(sys.argv[2]),Path(sys.argv[3]))
    elif sys.argv[1]=='--replay':
        for label in (601,6001):check(label,*map(int,sys.argv[2:]))
    elif sys.argv[1]=='--test':pass
    else:raise ValueError('Unknown command')
