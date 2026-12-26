"""Finite optimum, strict uniqueness and an off-grid refutation.
python -B unique.py [replay]  (replay also regenerates every sparse record).
"""
from tables import root,load,csv,sys
from math import inf
from cross12 import F,repeat
def check(replay=False):
    best=list(csv.DictReader((root.parent/'note12/winner601.csv').open()))
    assert len(best)==601
    for e,z in enumerate(best,700):
        assert (int(z['v100']),int(z['q']),int(z['ell1000']))==(90,7054,e)
        assert int(z['maxM'])<=1777 and float(z['peakHiApprox'])<8
        assert int(z['mseHi_e12'])-int(z['mseLo_e12'])==1
        if replay:
            m,d,a,b=repeat(90,7054,F(e,10))
            assert (m,d,a,b)==(int(z['maxM']),float(z['peakHiApprox']),int(z['mseLo_e12']),int(z['mseHi_e12']))
    T=max(int(z['mseHi_e12']) for z in best)
    assert T==4926677988149
    seen={};lb={};V=range(30,151,5)
    for n,q,e,h,k,bad,m,d,a,b in load(root/'base.csv.gz'):
        assert seen.get((n,e),4000)==q and q<=h<=7800
        seen[n,e]=h+1
        assert bad or (b==a+1 and m<=1777 and d<=8000000000 and k==3999)
        for j in range(q,h+1):
            lb[n,j]=max(lb.get((n,j),-1),inf if bad else a)
    assert seen=={(n,e):7801 for n in V for e in (7000,10000,13000)}
    assert len(lb)==95025 and lb.pop((90,7054))<=T
    need={p for p,v in lb.items() if v<=T}
    # Strict competitors only: no equality-only record can exclude a tie.
    rows=list(csv.reader((root.parent/'note12/sparse601.csv').open()))[1:]
    by={v:[] for v in V}
    for row in rows:
        n,l,e,h=map(int,row[:4])
        assert n in V and 700<=e<=1300 and 4000<=l<=h<=7800
        if replay:
            from physical import trace
            assert [str(z) if z is not None else '' for z in trace(F(n,100),F(e,10),l,7800)]==row[3:]
        if row[5] or int(row[8])>T:
            assert not (n==90 and l<=7054<=h)
            by[n].append((l,h,e))
    count=0
    for v in V:
        pending=sorted(q for n,q in need if n==v)
        anchors=[]
        while pending:
            j=pending[0];anchors.append(j)
            stop=max(h for l,h,_ in by[v] if l<=j<=h)
            pending=[q for q in pending if q>stop]
        assert all(sum(l<=j<=h for j in anchors)<=1 for l,h,_ in by[v])
        count+=len(anchors)
    for row in list(csv.reader((root.parent/'note12/cover601.csv').open()))[1:]:
        assert row in rows
        n,l,e,h=map(int,row[:4])
        for j in range(l,h+1):
            if (n,j) in lb:
                lb[n,j]=max(lb[n,j],inf if row[5] else int(row[8]))
    runner=min(lb.values())
    assert len(need)==2016 and count==362 and runner==4926936912326>T
    print('MSE x 1e12: best upper',T,'other lower',runner,'pending',len(need),'min extra strict cover',count)
    # Rational test of sqrt(runner/1e12)-sqrt(T/1e12)>delta.
    delta=F(583256,10**10)
    gap=F(runner-T,10**12)-delta**2
    assert gap>0 and gap**2>4*delta**2*F(T,10**12)
    for e,m0 in [(12970,1770),(12975,1774),(12978,1793),(12980,1760),(7310,1581),(7318,1558),(7320,1578)]:
        m,d,a,b=repeat(90,7054,F(e,100))
        assert m==m0
        if e!=7318:assert d<8
        # A voltage UPPER bound >8 is not proof of a violation. See tube.py.
        print('ell x 10000',e,'M',m,'peak upper ~',d,'MSE x 1e12',a,b)
if __name__=='__main__':check('replay' in sys.argv)
