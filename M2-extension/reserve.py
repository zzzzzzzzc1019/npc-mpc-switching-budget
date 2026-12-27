"""Transfer the exact rank radii to tightened switching and voltage limits.
Check radius.py and the inherited data first. --replay 0 1 regenerates all
6001 extra rows. The two integers support disjoint shards (start, stride).
"""
from fractions import Fraction as F
import csv,sys,gzip
from finite import all_known,bounds,upper,G,dense,trace
from radius import at,here
if not __debug__: raise RuntimeError("Enable assertions")
path=here/'challenger7393.csv.gz'
header=['ellE4','M','Dhi_nV','mseLo_e12','mseHi_e12']

def read():
    with gzip.open(path,'rt',encoding='ascii') as fh:
        r=csv.reader(fh)
        assert next(r)==header
        z=[tuple(map(int,row)) for row in r]
    assert [v[0] for v in z]==sorted(dense)
    assert all(0<=m<=1771 and 0<=d<=7799379090 and a+1==b for e,m,d,a,b in z)
    return z

def replay(start,stride):
    assert 0<=start<stride
    z=read()
    for i in range(start,len(z),stride):
        e,m,d,a,b=z[i]
        assert trace(F(105,100),F(e,100),7393,7393)[:7]==(7393,3999,'',m,d,a,b)
        if i%(100*stride)==start:print('replayed',e,flush=True)
    print('complete',start,stride,flush=True)

def audit():
    Z=list(all_known())
    for grid,key,label,m0,d0,e0,focus,swap,c in [
        (G,((90,7054),(90,7051)),601,1775,7904872212,12990,7020,'1543:17',7051),
        (dense,((105,7423),(105,7339)),6001,1773,7799379090,12966,7008,'2346:19',7393)]:
        a,b=key
        low,U=bounds((r for r in Z if r[2] in grid),key)
        assert len(low)==95025
        assert upper(U[a],grid)<min(v for p,v in low.items() if p!=a)
        assert max(row[6] for row in U[a].values())==U[a][e0][6]==m0
        assert max(row[7] for row in U[a].values())<=d0
        old=upper(U[b],grid)
        if label==601:
            assert b[1]==c
            other=old
            assert max(row[6] for row in U[b].values())<=m0
            assert max(row[7] for row in U[b].values())<=d0
        else:
            assert max(row[6] for row in U[b].values())==U[b][12964][6]==1776
            z=read()
            assert max(row[1] for row in z)==1771
            other,e=max((row[4],row[0]) for row in z)
            assert e==7013 and other-1>old
        with gzip.open(here/f'cover{label}.csv.gz','rt',encoding='ascii') as f:
            rows=list(csv.DictReader(f))
        assert all(int(r['M'])<=m0 and int(r['Dhi_nV'])<=d0 for r in rows)
        pivot,=[r for r in rows if int(r['ellE4'])==focus and r['path']==swap]
        out=int(pivot['mseLo_e12'])
        K=at(focus,label,c)
        assert K and all(r[6]<=m0 and r[7]<=d0 for r in K)
        worst=max(other,max(r[9] for r in K))
        assert worst<out
        print(label,'budget floor',m0,'D cap at least nV',d0,'challenger',c,'old',other,
              'band',max(r[9] for r in K),'loss separation',out-worst,flush=True)
if __name__=='__main__':
    if len(sys.argv)==1:audit()
    elif sys.argv[1]=='--replay':replay(*map(int,sys.argv[2:]))
    else:raise ValueError('Unknown command')
