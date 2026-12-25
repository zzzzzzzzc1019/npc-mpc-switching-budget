"""Verify continuous traps and optional entry paths. Python >=3.10, run without -O.
python -B certify.py; python -B certify.py --entry --cross for a second kernel.
"""
from fractions import Fraction as F
from pathlib import Path
import sys
import orbit
if not __debug__:raise RuntimeError('assertions required')
scale=10**12
# v, certified upper bound on grid step (ticks of 10^-12), nonperiodic prefix, cycle
cases=[
    ('0.4',600000,[5000000000,4856013800,4781616795],[4819467198,4780821655]),
    ('0.8',400000,[6000000000,5613086369,5580210194,5572390141,5618359553,
                   5476390940,5442792324,5542394862],[5608407750,5514495176,5547160235]),
    ('1.5',70000,[8000000000,6980140542,6862669367,6932401178,6852726363,
                  6834018959,6888326158,6973085377,7016204469],
     [7003416435,7065069344,7015589192])]
def check(v,bound,prefix,cycle,entry=False,cross=False):
    nodes=(prefix if entry else [])+cycle
    assert len(set(nodes))==len(nodes)
    assert all(abs(x-y)>2*bound for x in cycle for y in cycle if x!=y)
    if cross:
        import sweep
        sweep.vnum,sweep.vden=F(v).numerator,F(v).denominator
        sweep.U=10000*sweep.S//scale
        assert sweep.U*scale==10000*sweep.S
    ok=[]
    for q,t in zip(nodes,nodes[1:]+[cycle[0]]):
        m,r,a,b,k,lo,hi,radius=orbit.evaluate(q,scale,F(v))
        print(v,q,m,r,a,b,k,lo,hi,radius,flush=True)
        assert r==t and a>1777>=b and (m<=1777)==(q>=r)
        assert 0<radius
        if q in cycle:
            assert radius>1000*(bound+1)
            ok.append(m<=1777)
        if v!='0.4':assert hi<8*10**9
        if cross:
            p=sweep.trial(q)
            assert (p[1],p[8],p[10],p[11],p[9],p[2],p[3])==(m,r,a,b,k,lo,hi)
            L,R=p[6:8]
            assert L<=q<=R
            if q in cycle:assert L<=q-bound-1 and R>=q+bound+1
    assert any(ok) and not all(ok)
    print('verified',v,len(cycle),'grid step at most',bound,'/10^12',flush=True)

if __name__=='__main__':
    for args in cases:check(*args,entry='--entry' in sys.argv,cross='--cross' in sys.argv)
