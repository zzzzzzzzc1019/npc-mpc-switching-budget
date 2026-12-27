"""Check cross-scenario prefix exclusions and table timing from derived D2 rows.
Raw score margins are local MAT calculations. No physical feedback is simulated here.
"""
from pathlib import Path
from collections import defaultdict
from itertools import accumulate
import gzip,csv
if not __debug__:raise RuntimeError('Run without -O')
root=Path(__file__).resolve().parent
def rows(file):
    with gzip.open(root/(file+'.csv.gz'),'rt',encoding='ascii') as f:
        return [list(map(int,r)) for r in list(csv.reader(f))[1:]]
def slides(m):
    z=[0,*accumulate(m)]
    return [z[s+2000]-z[s] for s in range(len(z)-2000)]
def first(z):
    return next(i for i,v in enumerate(z) if v>1777)
def main():
    guards={s:(n,k,t) for s,n,k,t in rows('guard')}
    changes=rows('changes')
    available={s for s in guards}
    core={4,9,14,26,27,28,40,45,49,50}
    assert core|{19,24}==available
    assert all(n==4000 and 0<=k<n and t>10**6 for n,k,t in guards.values())
    banned=defaultdict(set)
    for s,k,q,a,b,i,j in changes:
        assert s in available and 0<=k<4000 and 7051<=q<=7057 and a!=b and 0<=min(i,j)<=max(i,j)<=3
        if s in core:banned[k].add(q)
    assert sorted([r for r in changes if r[0] in (19,24)])==[
        [19,801,7051,25,24,0,1],[24,1054,7056,16,15,1,0],[24,1054,7057,16,15,1,0]]
    all_q=set(range(7051,7058))
    assert all(7054 not in z for z in banned.values())
    assert [40,726,7051,21,12,0,1] in changes
    assert all([9,1232,q,3,6,1,0] in changes for q in (7056,7057))
    assert [min(r[1] for r in changes if r[0]==s) for s in (45,49,50)]==[2128,2848,2100]
    assert max(k for k,z in banned.items() if k<801 and 7051 in z)==726
    assert min(k for k,z in banned.items() if k>1054 and {7056,7057}<=z)==1232
    assert all(7051 not in banned[k] for k in range(727,1054))
    assert all(not banned[k]&{7056,7057} for k in range(802,1232))
    # Zero-based nominal update times. Every jittered time must retain the order.
    for J in (0,37,38):
        sizes=[max(0,h-l+1-2*J) for l,h in ((727,801),(802,1054),(1055,1232))]
        n=2*sizes[0]*sizes[1]*sizes[2]
        assert n=={0:6755100,37:37232,38:0}[J]
        print('J, time choices, schedules',J,sizes,n)
    for s in sorted(available-{19,24}):
        bad=[r for r in changes if r[0]==s and
             ((727<=r[1]<=964 and r[2]==7051) or (891<=r[1]<=1179 and r[2]==7056))]
        print('extra catches at J=37 for 764/928/1143',s,bad)
        if s in core:assert not bad
    assert 801-38<=726+38
    # Affine guard intersections and actual, measured counts.
    prefix=rows('locks')
    counts=rows('counts')
    excluded=set()
    for s,end,lo,hi,tick,cap in [(19,2874,7052,7070,801,200000000),
                                    (24,2566,7039,7055,1054,200000000),
                                    (23,2776,6801,6821,1910,100000000)]:
        subset=[r for r in prefix if r[0]==s]
        assert [r[1] for r in subset]==list(range(end+1))
        assert max(r[4] for r in subset)==lo and min(r[5] for r in subset)==hi
        assert min(r[6] for r in subset)>cap
        z=slides([r[3] for r in subset])
        assert first(z)==end-1999 and z[-1]==(1779 if s==19 else 1778)
        if s==23:continue
        excluded.update(range(lo,hi+1))
        for q in all_q:
            diff=[k for _,k,a,m,l,h,sl,w in subset if not l<=q<=h]
            assert diff==[r[1] for r in changes if r[0]==s and r[2]==q]
        data=[r for r in counts if r[0]==s]
        assert [r[1] for r in data]==list(range(4000))
        m=[r[-1] for r in data]
        assert m[:end+1]==[r[3] for r in subset]
        w=slides(m)
        peak=max(w)
        start=w.index(peak)
        assert (peak,start)==((1795,1961) if s==19 else (1800,1908))
        assert tick<start
        delta=1 if s==19 else -1
        m[tick]+=delta
        p=slides(m)
        assert max(p)==peak
        print(s,'worst start, excess, first before/after and number of bad windows before/after',
              start,peak-1777,first(w),first(p),sum(x>1777 for x in w),sum(x>1777 for x in p))
    assert excluded==set(range(7039,7071))
    assert min(abs(q-7054) for q in set(range(4000,7801))-excluded)==16
    print('PASS derived guards and counts. Closed-loop recovery after the first change remains untested.')
if __name__=='__main__':main()
