"""All minimizers on the 6001 grid for budgets 1760 through 1777.
Use after reserve.py (7393), finite.py and the inherited rank audits.
All bounds on mean squares are integers in units of 1e-12 A^2.
"""
import sys,csv,gzip
from finite import all_known,dense,upper,bounds,trace,F,here,header
from reserve import read as challenger
CODES=(7319,7320,7323,7325,7326)
CORE={(95,q) for q in CODES}
WIN=(105,7423);SECOND=(105,7339);ALT=(105,7393)
GUARD=5146652793520
if not __debug__:raise RuntimeError('Enable assertions')

def cutrows():
    with (here/'cuts.csv').open(encoding='ascii') as f:
        r=csv.reader(f)
        assert next(r)==header
        for row in r:
            yield tuple(x if i==5 or x=='' else int(x) for i,x in enumerate(row))

def rows():
    with gzip.open(here/'joint95.csv.gz','rt',encoding='ascii') as f:
        r=csv.reader(f)
        assert next(r)=='ellE4 q right M Dhi_nV mseLo_e12 mseHi_e12'.split()
        for row in r:yield tuple(map(int,row))

def replay(start,stride):
    assert 0<=start<stride
    for i,z in enumerate(cutrows()):
        if i%stride!=start:continue
        n,q,e=z[:3]
        assert trace(F(n,100),F(e,100),q,7800)[:7]==z[3:]
    for i,z in enumerate(rows()):
        if i%stride!=start:continue
        e,q,r,m,d,lo,hi=z
        assert trace(F(95,100),F(e,100),q,7326)[:7]==(r,3999,'',m,d,lo,hi)
        if i%(500*stride)==start:print('replayed',i,flush=True)
    print('complete',start,stride,flush=True)

def audit():
    old=list(all_known())
    targets=CORE|{WIN,ALT}
    orig,_=bounds(old)
    assert len(orig)==95025
    raw={p for p,l in orig.items() if l<=GUARD and p not in targets}
    Z,seen=bounds(old,raw|{WIN,SECOND})
    residual={p for p in raw if max(z[6] for z in seen[p].values())<=1775}
    rows1=list(cutrows())
    assert len(raw)==217 and len(residual)==len(rows1)==214
    assert [z[:2] for z in rows1]==sorted(residual)
    for n,q,e,r,k,bad,m,d,a,b in rows1:
        assert e in dense and n in range(30,151,5) and 4000<=q<=r<=7800
        assert (bad or m>1775 or a>GUARD)
        assert bad==('M' if m>1777 else '')+('V' if d>8000000000 else '')
        assert (bad and a==b=='') or (not bad and k==3999 and a+1==b)
    print('excluded outside seven designs',95025-len(targets)-len(raw),len(raw-residual),len(rows1))
    # The two highest budgets retain the original top two.
    win_hi=upper(seen[WIN],dense);second_hi=upper(seen[SECOND],dense)
    assert win_hi<min(v for p,v in orig.items() if p!=WIN)
    assert second_hi<min(v for p,v in orig.items() if p not in (WIN,SECOND))
    assert max(z[6] for z in seen[SECOND].values())==1776
    assert max(z[6] for z in seen[WIN].values())==1773
    H=challenger()
    alt_hi=max(z[-1] for z in H)
    assert max(z[1] for z in H)==1771 and second_hi<alt_hi-1
    # The five have the same loss, but their smallest feasible budgets differ.
    data={q:{} for q in CODES}
    count=0
    for e,q,r,m,d,a,b in rows():
        assert q in data and q<=r<=7326 and e in dense
        assert a>=0 and a+1==b and 0<=d<=8_000_000_000 and 0<=m<=1777
        for p in CODES:
            if q<=p<=r:
                assert e not in data[p]
                data[p][e]=(m,d,a,b)
        if e==7003:
            assert q==7319 and r==7326
            assert alt_hi<a and b<GUARD
        count+=1
    stats={}
    for q,Z in data.items():
        assert set(Z)==dense
        m,d,a,b=Z[7003]
        assert all(u[-1]<a for e,u in Z.items() if e!=7003)
        stats[q]=max(u[0] for u in Z.values())
        print(q,stats[q],max(u[1] for u in Z.values()),a,b)
    assert stats=={7319:1763,7320:1766,7323:1771,7325:1765,7326:1760}
    maxD=max(max(z[7] for z in seen[p].values()) for p in (WIN,SECOND))
    maxD=max(maxD,max(z[2] for z in H),max(u[1] for Z in data.values() for u in Z.values()))
    print('shared rows',count,'D cap at least nV',maxD)
    assert maxD==7983198294
    for B in range(1760,1778):
        choices=([WIN] if B>=1773 else [ALT] if B>=1771 else [(95,q) for q,m in stats.items() if m<=B])
        assert choices
        print(B,choices)
    # Inverse problem. All other designs are either infeasible below
    # 1776 or have a lower bound strictly above the largest target.
    for t,answer in [(2265,None),(2267,1773),(2268,1771)]:
        goal=t*t*10**6
        assert goal<GUARD
        ordered=[(1773,win_hi),(1771,alt_hi),(1760,data[7326][7003][3])]
        assert all(hi<=goal or hi-1>goal for _,hi in ordered)
        assert min((m for m,hi in ordered if hi<=goal),default=None)==answer
        if answer is None:assert win_hi-1>goal
        print('RMSE in mA',t,'minimum feasible budget <=1777',answer)
if __name__=='__main__':
    if len(sys.argv)==1:audit()
    elif sys.argv[1]=='--replay':replay(*map(int,sys.argv[2:]))
    else:raise ValueError('Unknown command')
