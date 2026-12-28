"""Recreate the seed from six physical scales, verify input, strict ties and guard values.
Requires no simulation archive. No MATLAB. Run without -O."""
from fractions import Fraction as F
from pathlib import Path
import sys, json, math,csv
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'m2_datafree_r1'))
import window as win
import cold
sys.path.insert(0,str(here.parent/'m2_joint_r2'))
from proof_points import trace
if not __debug__:raise RuntimeError('use full assertions')
u=[win.trial(p,q) for p,q in win.generate()]
ok=[j for j in u if j['feasible']]
assert len(ok)==2
value=lambda j:max(y['Rhi_nA'] for y in j['scenarios'])
best=min(ok,key=value)
assert (best['iv'],best['iw'],value(best))==(1777360,8531,2328749103)
input_table=(here/'tails'/'input.txt').read_text().splitlines()
assert input_table==[str(value(best))]+[' '.join(map(str,cold.ref(k))) for k in range(4002)]
assert input_table==(here.parent/'m2_joint_r1'/'input.txt').read_text().splitlines()
edge=json.loads((here.parent/'m2_joint_r2'/'edge.json').read_text())
a,b=F(edge['v_coeff']),F(edge['code_coeff'])
q=8531
v=a+b*q
tie=trace(v,q,7,35);plus=trace(v,q,7,35,1)
assert tie['ties'][0][:3]==[25,18,9] and tie['first_excess'][0]==36
assert plus['actions'][25]==22 and plus['first_excess'] is None
g=trace(F(563853,1000000),q,7,327)
assert g['first_excess'][0]==326
rows=list(csv.DictReader((here/'first_code.csv').open()))
assert [int(row['q']) for row in rows]==list(range(7865,9474))
for row in rows:
    k=int(row['q']);z=int(row['p_min'])
    assert z==math.floor(10**6*(a+b*k))+1 and z+999==int(row['p_max_certified_strip'])
    assert F(row['lambda_v_min'])*10**6==z and F(row['lambda_sw'])*10**6==k
for name in ('0_100000000_100000_150000','80000000_100000000_0_100000','0_100000000_120000_150000','90000000_100000000_135000_150000'):
    tail=(here/'tails'/f'direct_{name}_3999.txt').read_text().splitlines()
    assert tail[-1]==f'EXCLUDED microBox={name}' and ' live=0 ' in tail[-2]
summary=dict(seeds=u,tie_8531=tie['ties'],failure=tie['first_excess'],first_code_failure=g['first_excess'],affine=[float(a),float(10**6*b)],checked_codes=len(rows))
print({k:v for k,v in summary.items() if k!='seeds'})
(here/'crosscheck.json').write_text(json.dumps(summary,indent=1))
