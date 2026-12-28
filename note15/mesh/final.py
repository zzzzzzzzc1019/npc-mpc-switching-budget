"""Compose published closed-loop repair certificates. Recompute source tables first if untrusted."""
import json,sys,csv
from fractions import Fraction as F
from pathlib import Path
if not __debug__:raise SystemExit('assertions required')
sys.dont_write_bytecode=True
import certify
here=Path(__file__).resolve().parent
def read(path):
    return json.loads((here/(path+'.json')).read_bytes())
def report(key):
    r=read(key)
    v,q,w,step,exclude=certify.cases[key]
    assert r['id']==key and r['inputs']==[v,q,w,step,exclude]
    assert r['n']==600000//step+1-(exclude is not None)
    assert r['Dhi12']<=8*10**12
    assert (r['maxM']>1777)==bool(r['bad_e6'])
    assert r['bad_e6']==sorted(set(r['bad_e6']))
    assert all(700000<=e<=1300000 and e%step==0 and e!=exclude for e in r['bad_e6'])
    lo,hi=r['MSE_passing12']
    assert lo<=hi<=lo+1
    return r
def run():
    # The seven overlapping closed obstructions are derived in repairproof/repair.py.
    with (here.parent/'repairproof'/'intervals.csv').open() as f:segments=list(csv.DictReader(f))
    low=cur=F(segments[0]['q_lo'])
    for s in segments:
        assert int(s['window_M'])>1777 and 70000<=int(s['e5'])<=130000
        assert F(s['q_lo'])<=cur<F(s['q_hi'])
        cur=F(s['q_hi'])
    assert len(segments)==7 and low<7368-47 and cur>7411
    a=read('../repairproof/additional')
    assert a['v6']==1063000 and a['e6']==1296323 and F(a['left_q'])==cur
    assert a['left_excluding_tie']['M']==1785 and a['right_including_tie']['M']==1770
    assert F(a['right_including_tie']['peak_Dhi'])<8 and a['right_including_tie']['critical_choice']==3
    lo,hi=map(F,a['at']['beta48'])
    b=report('beta_large')
    v,q,w,step,ex=b['inputs']
    assert v==1063000 and ex==a['e6'] and step==1 and not b['bad_e6']
    assert F(74121,10)<F(q,10**12)<lo<=hi<F(q+w,10**12)<F(74122,10)
    assert read('../third/joined')['integer_repair_exact']==46
    for n,e,m in ((7412,1296323,1785),(7413,1296322,1785),(7414,1296319,1778)):
        z=certify.precise(e,1063000,n*10**12,0)
        assert z[1]==m>1777
        print('Direct obstruction:',n,e,m)
        if n>=7413:
            item=report('plus'+str(n-7368)+'_large')
            assert item['bad_e6']==[e] and item['maxM']==m
    u=report('plus47_large')
    assert u['inputs']==[1063000,7415*10**12,0,1,None] and not u['bad_e6']
    print('G600001 at v=1.063: real nearest beta attained; nearest integer q=7415, delta +47.')
    if (here/'tenth_large.json').is_file():
        t=report('tenth_large')
        assert t['inputs']==[1063000,74122*10**11,0,1,None]
        if t['bad_e6']:print('7412.2 failed',t['bad_e6'])
        else:print('Nearest 0.1-grid repair is 7412.2, delta +44.2.')
    for name in ('center','off','old','center_large','old_large','plus47_large','beta_large'):
        t=report(name)
        print(name,t['n'],len(t['bad_e6']),t['maxM'],t['MSE_passing12'])
    assert 1295670 in report('center')['bad_e6'] and 1295670 in report('center_large')['bad_e6']
if __name__=='__main__':run()
