"""Check the logical joins. Regenerate the source certificates before independent reproduction."""
from pathlib import Path
from fractions import Fraction as F
import csv,json
if not __debug__:raise SystemExit("Assertions required")
folder=Path(__file__).resolve().parent
base=folder.parent
P=10**12
def read(p):return json.loads(p.read_text(encoding='utf8'))
def ok(r):return r['M']<=1777 and F(r['peak_Dhi'])<=8
def gmesh(r,v,q,width):
    assert r['inputs']==[v,q,width,10,None]
    assert r['n']==60001 and not r['bad_e6']
    assert r['maxM']<=1777 and r['Dhi12']<=8*P
def main():
    with (base/'repairproof'/'intervals.csv').open() as f:
        a=list(csv.DictReader(f))
    assert len(a)==7
    for r in a:
        assert 70000<=int(r['e5'])<=130000
        assert int(r['last_k'])-int(r['first_k'])==1999 and int(r['window_M'])>1777
    assert all(F(t['q_lo'])<=F(s['q_hi'])<F(t['q_hi']) for s,t in zip(a,a[1:]))
    x=F(a[0]['q_lo']);y=F(a[-1]['q_hi'])
    assert x<=7322<7368<y
    old=read(base/'repairproof'/'additional.json')
    assert old['e6']==1296323 and old['v6']==1063000
    assert F(old['left_q'])<=y and F(old['right_q'])>=7413
    assert old['left_excluding_tie']['M']>1777 and ok(old['right_including_tie'])
    b=read(base/'mesh'/'beta.json')
    gmesh(b,1063000,7412119860084160,10)
    blo,bhi=map(F,old['at']['beta48'])
    assert 7412<F(b['inputs'][1],P)<blo<=bhi<F(b['inputs'][1]+b['inputs'][2],P)<7413
    curr=read(folder/'events.json')
    assert curr['v6']==1063000 and curr['e6']==1296322 and curr['shared_middle_commands']==3970
    d,g=curr['delta'],curr['gamma']
    assert d['outer']==[7412,7413] and g['outer']==[7413,7414]
    dlo,dhi=map(F,d['entry']['delta48']);glo,ghi=map(F,g['entry']['gamma48'])
    assert bhi<dlo<=dhi<7413<glo<=ghi<7414
    assert ok(d['before_excluding_tie']) and ok(g['after_including_tie'])
    assert d['after_including_tie']['M']==g['before_excluding_tie']['M']>1777
    z=curr['extra_previous_at_7414']
    assert z['e6']==1296323 and z['M']<=1777 and z['peak_Dhi12']<=8*P
    assert 7368-x>46
    report=dict(G_double_size=60003,
                continuous_repair='beta - 7368, attained at beta',
                lower_code_ceil_fails=7413,
                integer_repair_at_least=46,
                both_extras_at_7414=True,
                larger_grid='Only lower bounds transfer to the superset')
    # Optional dependency for an exact integer repair claim.
    p=base/'mesh'/'plus46.json'
    if p.is_file():
        r=read(p);gmesh(r,1063000,7414*P,0)
        report['integer_repair_exact']=46
    s=json.dumps(report,indent=2)
    (folder/'joined.json').write_text(s+'\n',encoding='utf8');print(s)
if __name__=='__main__':main()
