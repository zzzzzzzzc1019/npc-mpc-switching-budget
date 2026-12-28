"""Exact local obstruction at 1.296322 and its interaction with the 1.296323 event."""
from fractions import Fraction as F
from pathlib import Path
import json,sys
if not __debug__:raise SystemExit('Use assertions')
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root.parent/'repairproof'),str(root.parent/'mesh')]
import edge,certify
E6=1296322
T=10**12
def event(name,k,lo,ext):
    bracket=F(lo,T),F(lo+1,T)
    assert ext[0]<bracket[0]<bracket[1]<ext[1]
    settings=dict(rat=F(E6,100),critical=k,labels=(6,3),bracket=bracket,outer=ext)
    e,x,l=edge.prove(0,**settings)
    h,y,r=edge.prove(1,**settings)
    assert e==h and l['critical_choice']==6>r['critical_choice']==3
    assert e['m1']-e['m2']==1
    assert next(j for j,(u,w) in enumerate(zip(x,y),30) if u!=w)==k
    keys={'alpha48':name+'48','choice1':'choice6','choice2':'choice3',
          'F1':'F6','F2':'F3','m1':'m6','m2':'m3'}
    return dict(outer=ext,bracket12=[lo,lo+1],entry={keys.get(key,key):v for key,v in e.items()},
                before_excluding_tie=l,after_including_tie=r),x,y
def main():
    first,x,y=event('delta',3164,7412560415670047,[7412,7413])
    last,y1,z=event('gamma',1164,7413048280510469,[7413,7414])
    assert y==y1
    a=first['before_excluding_tie']
    b=first['after_including_tie']
    c=last['after_including_tie']
    assert all(t['M']<=1777 and F(t['peak_Dhi'])<=8 for t in [a,c])
    assert b['M']>1777
    # The shared path has the same performance despite excluding a different
    # comparison when certifying each end of the interval.
    for key in ['M','first_failure','peak_Dhi','MSE']:
        assert b[key]==last['before_excluding_tie'][key]
    # Check the preceding extra scenario at the next integer beyond gamma.
    prev=certify.precise(1296323,1063000,7414*T,0)
    assert prev[1]<=1777 and prev[3]<=8*T
    out=dict(e6=E6,v6=1063000,delta=first,gamma=last,
             shared_middle_commands=len(y),extra_previous_at_7414=dict(e6=prev[0],M=prev[1],peak_Dhi12=prev[3],MSE12=prev[4:6]))
    data=json.dumps(out,indent=2)
    print(data,flush=True)
    (root/'events.json').write_text(data+'\n',encoding='utf8')
if __name__=='__main__':main()
