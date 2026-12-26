"""Exact minimum excursion, mandatory decision and one-sample intervention.
All claims concern this finite restart, not the Simulink plant.
"""
from tube import forced,bracket,Q,F,ceil
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note12'))
from replay_schedule import repeat
def limits(k,arm):
    if arm in ('low','high'):
        if k==844:return 7048,7059
        if k==1869:return (7048,7051) if arm=='low' else (7052,7060)
        return (7048,7060)
    if arm=='pulse':p=7060 if k==844 else 7054
    elif arm=='hold':p=7060 if k>=844 else 7054
    elif arm=='before':p=7060 if k==843 else 7054
    elif arm=='after':p=7060 if k==845 else 7054
    elif arm=='base':p=7054
    else:raise ValueError(arm)
    return p,p
def run():
    intervals=[];actions={}
    for arm in ['low','high','pulse','hold','base','before','after']:
        good=arm in ('pulse','hold')
        rows,k,m,history=forced(90,7054,12978,stop=3999 if good else None,
                               limits=lambda k:limits(k,arm),require_pass=good)
        a=bracket(rows,1)[0];b=bracket(rows,-1)[0]
        lo=F(12978*Q,10000*(Q+a));hi=F(12978*Q,10000*(Q-b))
        intervals.append((lo,hi))
        act={k:t for *_,k,t,j in rows if t>=0}
        actions[arm]=act
        assert set(act)==set(range(30,k+1))
        if not good:
            assert m>1777 and k==(1993 if arm=='low' else 1995)
        else:
            assert len(history)==4000 and k==3999
            m=max(sum(history[y:y+2000]) for y in range(2001))
            assert m==(1767 if arm=='pulse' else 1768)
        print(arm,k,m,act[844],act[1869],a,b,flush=True)
    assert all(actions[z]==actions['high'] for z in ('base','before','after'))
    assert all(actions['low'][k]==actions['high'][k] for k in range(30,1869))
    assert actions['low'][1869]!=actions['high'][1869]
    assert actions['pulse'][844]!=actions['high'][844]
    lo=max(a for a,b in intervals);hi=min(b for a,b in intervals)
    assert lo<F(12978,10000)<hi
    print('common inner interval',lo,hi)
    print('inward at 1e-14',ceil(lo.numerator*10**14,lo.denominator),hi.numerator*10**14//hi.denominator)
    for arm in ('base','pulse','hold','before','after'):
        m,d,a,b=repeat(90,lambda k:limits(k,arm)[0],F(12978,100))
        assert m=={'base':1793,'pulse':1767,'hold':1768,'before':1793,'after':1793}[arm] and d<8
        print(arm,m,round(d,11),a,b,flush=True)
if __name__=='__main__':run()
