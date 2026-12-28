"""Check the leftmost weight after seven-plus-eleven prefix exclusions.
Use directed integer enclosures on every extra plant. One tie is discharged separately."""
import sys,json
from pathlib import Path
from fractions import Fraction as F
if not __debug__:raise RuntimeError('enable assertions')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base.parent/x) for x in ['mesh','repairproof']]
from certify import precise,P
from edge import prove
a=7416378631685092
x=12963184
def edge():
    both=[prove(j,rat=F(x,1000),critical=3215,labels=(3,6),bracket=(F(a,P),F(a+1,P)),outer=(F(a,P),F(a+1,P))) for j in range(2)]
    (event,u,left),(copy,v,right)=both
    assert event==copy and next(i for i,z in enumerate(zip(u,v),30) if z[0]!=z[1])==3215
    assert left['critical_choice']==3<right['critical_choice']==6
    assert left['M']==1785 and right['M']==1771 and F(right['peak_Dhi'])<8
    assert event['m1']==2 and event['m2']==1
    event['omega48']=event.pop('alpha48')
    return json.loads(json.dumps(dict(e7=x,band12=[a,a+1],event=event,left_including_tie=left,right_excluding_tie=right)))
def other():
    out=[]
    for e in range(12962600,12963501):
        if e!=x:out.append(precise(F(e,10),1063000,a,1))
        if e%100==0:print(e,flush=True)
    assert len(out)==900 and all(r[1]<=1777 and r[3]<=8*P for r in out)
    return dict(n=len(out),exclude=x,band12=[a,a+1],maxM=max(r[1] for r in out),
                maxDhi12=max(r[3] for r in out),maxMSEhi12=max(r[5] for r in out))
def check(name,data):
    print(data,flush=True)
    f=base/(name+'.json')
    if '--new' in sys.argv:
        with f.open('x') as z:z.write(json.dumps(data,indent=2)+'\n')
    else:assert data==json.loads(f.read_bytes())
if __name__=='__main__':
    check('omega',edge())
    if '--edge' not in sys.argv:check('other',other())
