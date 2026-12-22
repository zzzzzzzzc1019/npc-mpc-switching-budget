import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Replay the positive boxes, and check a separating scenario with the earlier kernel."""
from transition import *

from survey import layers,H as old_scale
from npc2_certify import proof

assert __debug__
cut=F('.0007')
for n in (20,21):
    B=1777*n//2000
    row=list(layers(F('1.3'),n))[-1]
    first=min(l for w,a,l,r,i,j in row if sum(map(int,w))<=B)
    print(n,'ell 1.3 first good lower',dec(F(first,10000*old_scale)),flush=True)
    assert F(first,10000*old_scale)>cut
    for x,m in zip(['.0006180','.0006182','.00061842','.0006185'],[18 if n==20 else 20,16,18 if n==20 else 20,16]):
        e=F('1.245')
        result=proof(F(x),[(e,e)]*n,F('0.000000001'))
        assert result and sum(result[1])==m
        print(n,x,'+/- 1e-9',m,flush=True)
with Path(__file__).with_name('local.csv').open() as f:
    inside=list(csv.DictReader(f))
    assert all(int(r['upper_scaled'])<cut*S for r in inside)
tasks=load()
assert [(F(r['ell0']),F(r['ell1'])) for r in inside]==sorted(k for k,v in tasks.items() if not all(v.values()))
verified={20:0,21:0}
for box,todo in sorted(tasks.items()):
    if not all(todo.values()):
        continue
    for n,row in enumerate(tree(box,max(todo)),1):
        if n not in todo:
            continue
        B=1777*n//2000
        assert runs((w for x,y,w,p in row),B)==1
        right=[sum(map(int,w)) for x,y,w,p in row if y==X]
        assert right and max(right)<=B
        verified[n]+=1
print('outside replayed',verified,'local boxes',len(inside))
