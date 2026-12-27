"""When can the command change before the optimal weight changes?
Use interval leaf enclosures to reject distant contenders, isolate the
remaining scalar guard, and compare the two radii without rounded floats.
"""
import csv,gzip,sys
from collections import defaultdict
from band import here,F,Q,delta
from roots import root

def audit(label):
    assert label in (601,6001)
    co=label==601
    bins=defaultdict(list)
    with gzip.open(here/f'cover{label}.csv.gz','rt') as f:
        for z in csv.DictReader(f):
            bins[int(z['ellE4'])].append((int(z['startTick']),int(z['endTick']),z['path']))
    assert set(bins)==set(range(7000,13001,10 if co else 1))
    candidates=[]
    for e,Z in bins.items():
        assert len({p for _,_,p in Z})==len(Z)
        actual=[r for r in Z if r[0]<=0<=r[1]]
        assert len(actual)==1,(e,actual)
        for l,r,p in Z:
            if l<=0<=r:continue
            # Exact distance from x0 to this closed outer interval.
            t=l if l>0 else r
            distance=F(e*abs(t),10000*(Q+t))
            candidates.append((distance,e,t,p,actual[0][2]))
    candidates.sort()
    lower,e,t,path,orig=candidates[0]
    assert len(bins[e])==2 and '|' not in path and '|' not in orig
    k,b=map(int,path.split(':'));step,a=map(int,orig.split(':'))
    assert k==step
    q=7054 if co else 7423;side=1 if t>0 else -1
    assert (e,k,a,b,side)==((7630,3327,7,4,-1) if co else (11871,369,9,10,-1))
    radius=delta if co else F(1,10**6)
    lo,hi,tie=root(90 if co else 105,q,e,k,a,b,side,radius)
    assert (lo,hi,tie)==((7271434585,7271434586,'open') if co else (167808923,167808924,'closed'))
    assert lower<=F(lo,10**18) and F(hi,10**18)<candidates[1][0]
    value=F(662201275585 if co else 941950359765,hi)
    print(label,'centre',e,'command tick bracket',lo,hi,'endpoint',tie,
          'next leaf lower',float(candidates[1][0]),'selection/command ratio >',value.numerator//value.denominator)
    return lo,hi,tie
if __name__=='__main__':
    for i in (list(map(int,sys.argv[1:])) or [601,6001]):audit(i)
