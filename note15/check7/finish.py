"""Check nearest repairs by lower obstructions and upper feasibility summaries.
Rerun the referenced simulations before using the summaries independently."""
import json,csv,sys
from fractions import Fraction as F
from pathlib import Path
if not __debug__:raise RuntimeError('enable assertions')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'mesh'))
import extend
from final import report
from omega import a,x,edge,P
def read(name):return json.loads((base/(name+'.json')).read_bytes())
def inside(i):
    return (7000000<=i<=13000000 and i%10==0) or 12962600<=i<=12963500
def load(name,fast):
    with (base/(name+'.csv')).open() as f:
        it=csv.reader(f);assert next(it)==extend.fields
        rows=[tuple(map(int,r)) for r in it]
    for t in rows:
        e,c,lo,hi,b,k,m=t
        assert inside(e) and lo<=c*(P//10)<=hi and 0<=b==k-1999<=2000 and m>1777
        if not fast:assert t==extend.witness(e,c)
    return rows
def exclude(fast=False):
    with (base.parent/'repairproof'/'intervals.csv').open() as f:old=list(csv.DictReader(f))
    assert len(old)==7
    spans=[];start=cur=F(old[0]['q_lo'])
    for r in old:
        l,h=F(r['q_lo']),F(r['q_hi'])
        assert 70000<=int(r['e5'])<=130000 and int(r['window_M'])>1777 and l<=cur<h
        cur=h;spans.append((l,h))
    rows=load('extension',fast)
    assert len(rows)==11 and extend.chain(rows)==(a,rows)
    end=F(a,P)
    assert start<7368-(end-7368) and 74163<F(10)*end<74164
    spans.append((cur,end))
    spans.extend((F(r[2],P),F(r[3],P)) for r in load('integers',fast))
    for step,reach in [(1,54),(10,484)]:
        unknown=[]
        for i in range(7368*step-reach,7368*step+reach+1):
            q=F(i,step)
            if not any(l<=q<=r for l,r in spans):unknown.append(i)
        assert unknown==[7368*step+reach]
        print('Remaining on 1/'+str(step)+' lattice:',unknown[0],'/',step)
    e=read('omega')
    if not fast:assert edge()==e
    assert e['band12']==[a,a+1] and e['e7']==x and inside(x)
    assert e['left_including_tie']['M']==1785 and e['right_excluding_tie']['M']==1771
    assert F(e['right_excluding_tie']['peak_Dhi'])<=8
    lo,hi=map(F,e['event']['omega48'])
    assert end<lo<=hi<F(a+1,P) and start<2*7368-hi
    print('Excluded through the tie, including the same-distance negative direction.')
def upper():
    assert 901+600001-len([i for i in range(12962600,12963501) if i%10==0])==600811
    b=report('old_large');old=read('local_1050000_74230')
    assert b['inputs']==[1050000,7423*P,0,1,None] and not b['bad_e6']
    assert (old['v6'],old['q10'],old['first'],old['last'],old['n'])==(1050000,74230,12962600,12963500,901)
    assert not old['bad_e7'] and max(old['maxM'],b['maxM'])==1774 and old['Dhi12']<=8*P
    assert old['MSEhi12']<b['MSE_passing12'][0]
    for q10,key in ((74220,'plus54_large'),(74164,'fine484')):
        g=report(key);l=read('local_1063000_'+str(q10))
        assert g['inputs']==[1063000,q10*(P//10),0,1,None] and not g['bad_e6']
        assert l['v6']==1063000 and l['q10']==q10
        assert (l['first'],l['last'],l['n'])==(12962600,12963500,901)
        assert l['maxM']<=1777 and l['Dhi12']<=8*P and not l['bad_e7']
        assert l['MSEhi12']<g['MSE_passing12'][0]
        if q10==74220:assert b['MSE_passing12'][1]<g['MSE_passing12'][0]
        else:assert b['MSE_passing12'][0]>g['MSE_passing12'][1]
        print('Nearest repair at',q10,'/10, maxM',max(g['maxM'],l['maxM']),'MSE*1e12',g['MSE_passing12'])
    g=report('omega_large');l=read('other')
    assert g['inputs']==[1063000,a,1,1,None] and not g['bad_e6']
    assert (l['n'],l['exclude'],l['band12'])==(900,x,[a,a+1])
    assert l['maxM']<=1777 and l['maxDhi12']<=8*P
    print('Real repair infimum not attained. At the tie choose 3. On the open right choose 6.')
if __name__=='__main__':
    exclude('--fast' in sys.argv)
    if '--lower' not in sys.argv:upper()
