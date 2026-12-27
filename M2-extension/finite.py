"""Map single additions and two different set-size questions using M2 evidence.
Run with --generate once to create extra.csv, then --replay to recompute.
All loss thresholds are mean squares in 1e-12 A^2, not RMSE.
"""
from pathlib import Path
import sys,csv,math
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'note13'))
from tables import root,load,header
from physical import trace,F
if not __debug__:raise RuntimeError('Enable assertions')
P=(90,7054);B=(90,7051);C=(90,7067);E=(100,7278)
G=set(range(7000,13001,10));dense=set(range(7000,13001));new=dense-G
T2=4956730143994
def needed():
    # Small set of old-grid supplements; no new inductance in this group.
    old={7010:[(70,6846),(100,7051),(75,7413)],
         7020:[(90,7095),(90,7096),(105,7316)],
         7030:[(115,7673),(65,6796)],
         7050:[(105,7337)],7540:[(90,7008)]}
    S={(n,q,e) for e,L in old.items() for n,q in L}
    for z in load(root/'p04.csv.gz'):
        if not z[5] and z[-1]>=T2:
            e=z[2]
            S.add((*B,e))
    for e in (7002,7017,7007,7021,7035,7036,7039,7042,7079,7084,7019,7037,7047,7049,7009):
        S.add((*C,e))
    for e in (7009,7025):S.add((*E,e))
    for e in (7037,7047,7049):S.add((100,7269,e))
    for q,e in [(7051,7017),(7053,7017),(7055,7532),(7058,7018),(7059,7018),(7060,7018),
                (7061,7018),(7062,7018),(7063,7011),(7064,7011),(7065,7009),(7066,7009)]:
        S.add((90,q,e))
    S.add((105,7227,7016))
    return sorted(S)

def supplemental():
    for n,q,e in needed():
        yield (n,q,e,*trace(F(n,100),F(e,100),q,7800)[:7])

def read_more():
    with (here/'extra.csv').open(encoding='ascii') as f:
        rows=csv.reader(f)
        assert next(rows)==header
        Z=[tuple(x if not x or j==5 else int(x) for j,x in enumerate(r)) for r in rows]
    assert [z[:3] for z in Z]==needed()
    return Z
def all_known():
    for key in ['base','cert601','cert602M','cert602V','cert608','cert6001','cert61','p04']:
        yield from load(root/(key+'.csv.gz'))
    yield from read_more()

def bounds(data,designs=()):
    low={};full={d:{} for d in designs}
    for z in data:
        n,l,e,r,k,bad,m,d,a,b=z
        assert 4000<=l<=r<=7800 and n in range(30,151,5) and e in dense
        assert bad==('M' if m>1777 else '')+('V' if d>8000000000 else '')
        assert (bad and a==b=='') or (not bad and k==3999 and a+1==b)
        lower=math.inf if bad else a
        for q in range(l,r+1):
            p=n,q
            low[p]=max(low.get(p,0),lower)
            if p in full:
                old=full[p].setdefault(e,z)
                assert old[4:]==z[4:]
    return low,full
def upper(rows,domain):
    assert set(rows)==domain and not any(z[5] for z in rows.values())
    return max(z[-1] for z in rows.values())
def analyze():
    z=list(all_known())
    old,known=bounds((r for r in z if r[2] in G),[P,B,C,E])
    assert len(old)==95025
    U={k:upper(h,G) for k,h in known.items()}
    assert U[P]==4926677988149 and U[B]==T2+1
    assert min(v for p,v in old.items() if p!=P)==T2
    # A fallback with a complete feasible upper certificate, even at all seven failures.
    _,large=bounds((r for r in z if r[2] in dense),[(105,7423)])
    assert upper(large[105,7423],dense)==5131853413636
    p04={t[2]:t for t in load(root/'p04.csv.gz')}
    assert set(p04)==dense
    keep={};drop={};tied=set();bad={e for e,t in p04.items() if t[5]}
    other=sorted((loss,p) for p,loss in old.items() if p!=P)
    for e in sorted(new-bad):
        y=p04[e];ub=max(U[P],y[-1])
        if ub<T2:
            keep[e]=T2-ub
            continue
        extra=[r for r in z if r[2]==e]
        extraLB,seen=bounds(extra,[B,C,E])
        out=[]
        for p,h in seen.items():
            if e in h and not h[e][5] and max(U[p],h[e][-1])<y[-2]:
                out.append(p)
        if out:
            drop[e]=out[0];continue
        shared=[r for r in extra if r[0]==90 and r[1]<=7051<=7054<=r[3] and not r[5]]
        tie=bool(shared) and U[B]<y[-2]
        if tie:tied.add(e)
        gap=math.inf
        for value,p in other:
            if p==B and tie:continue
            gap=min(gap,max(value,extraLB.get(p,0))-ub)
            if value>ub+gap:break
        assert gap>0,(e,gap)
        if not tie:keep[e]=gap
    assert len(keep)+len(drop)+len(tied)+len(bad)==5400
    print('single additions: preserved, strictly better competitor, exact ties, failed',len(keep),len(drop),sorted(tied),sorted(bad))
    print('strictly beaten at',sorted(drop))
    print('uniform lower gap',min(keep.values()),'e-12 A2')
    # Large joint addition, excluding only points individually infeasible for P04.
    together=dense-bad
    u=upper({e:p04[e] for e in together},together)
    L,_=bounds((r for r in z if r[2] in together))
    rivals=sorted((a,p) for p,a in L.items() if p!=P)
    assert len(L)==95025
    print('joint additions',len(together-G),'upper',u,'rival lower',rivals[:3])
    assert rivals[0][0]>u
    assert len(keep)==5372 and tied=={7047,7049} and len(drop)==19 and len(bad)==7
    return keep,drop,tied,bad
if __name__=='__main__':
    if '--generate' in sys.argv:
        rows=list(supplemental())
        with (here/'extra.csv').open('x',encoding='ascii',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)
    if '--replay' in sys.argv:
        from replay_proofs import records
        assert list(supplemental())==read_more()
        seen=set(records('base'))|set(records('tiers'))|set(load(root/'p04.csv.gz'))|set(read_more())
        rest=set(all_known())-seen
        assert len(rest)==15
        for row in sorted(rest):
            n,q,e=row[:3]
            assert trace(F(n,100),F(e,100),q,7800)[:7]==row[3:]
        print('replayed supplemental and residual witnesses',len(read_more()),len(rest),'total distinct records',len(seen)+len(rest))
    analyze()
