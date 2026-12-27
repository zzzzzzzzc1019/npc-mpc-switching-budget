"""A retrospective extension of the paired D2 tests by three scenarios.
Scores are compared at published precision. No extrapolation between points.
"""
from pathlib import Path
import csv
from decimal import Decimal as D
from itertools import product
from replay import read
def audit():
    root=Path(__file__).resolve().parents[2]
    with (root/'note13'/'D2.csv').open(encoding='ascii') as f:
        prev={r['source']:r for r in csv.DictReader(f)}
    current={int(z['id']):z for z in read('runs.csv')}
    def take(i):
        r=prev[i] if isinstance(i,str) else current[i]
        code=int(r['code']);v=D(r['lambda_v'])
        assert v==(D('.8') if code in (6811,6822) else D('1.05'))
        return code,D(r['ell']),int(r['maxM']),D(r['peakV']),D(r['rmseA'])
    groups=((16,17,18,19),(36,37,38,39),('S05',41),('S10',43),('S15',45))
    ell=list(map(D,['1.2915','1.2925','1','0.7','1.3']))
    def subset(jobs):
        data={}
        for j in jobs:
            for i in groups[j]:
                code,e,m,d,r=take(i)
                assert e==ell[j]
                data.setdefault(code,[]).append((m,d,r))
        return data
    base=subset([0,1])
    feasible=lambda t:all(m<=1777 and d<=8 for m,d,r in t)
    assert len(base)==4 and {q for q,y in base.items() if feasible(y)}=={7521,7423}
    for i in (40,42,44):
        q,e,m,d,r=take(i)
        assert q==6822 and e==ell[(i-40)//2+2]
        assert feasible([(m,d,r)])==(i!=44)
    count=0
    for a,b,c in product((0,1),repeat=3):
        active=[0,1]+[k for k,t in enumerate((a,b,c),2) if t]
        data=subset(active)
        # An old hard failure stays decisive even without new measurements.
        values={}
        for q,y in data.items():
            if feasible(y):
                assert len(y)==len(active)
                values[q]=tuple(map(max,zip(*y)))
        assert set(values)=={7521,7423}
        winner=7423 if a or b else 7521
        assert values[winner][2]<values[7423+7521-winner][2]
        count+=winner==7423
        print('added',a,b,c,'winner',winner,'worst',values[winner])
    assert count==6
    print('all five scenarios',values)
    assert all(any(m>1777 for m,_,_ in base[q]) for q in (6811,6822))
    for budget in range(1778):
        winners=sorted((r,q) for q,(m,d,r) in values.items() if m<=budget and d<=8)
        assert (winners[0][1] if winners else None)==(None if budget<1758 else 7521 if budget<1770 else 7423)
    print('five-point decision: no choice up to 1757, 7521 at 1758..1769, 7423 at 1770..1777')
    # One more fully paired scenario if the reserve block V4 completed.
    for i in ('S20',62):
        q,e,m,d,r=take(i)
        assert e==D('1.29') and q==(7521 if i=='S20' else 7423)
        values[q]=tuple(map(max,zip(values[q],(m,d,r))))
    assert values[7521][0]==1764 and values[7423][0]==1770
    assert values[7423][2]<values[7521][2] and max(v[1] for v in values.values())<=8
    print('six scenarios',values)
if __name__=='__main__':audit()
