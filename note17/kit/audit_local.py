"""Offline proof-ledger checker. Python 3.9+, no external packages.
Checks coverage, inequalities, two numerical summaries and the winner's
global requirements rectangle, conditional on the supplied simulation bounds.
This does not re-integrate the physical model.
"""
import csv
from collections import Counter,defaultdict
from pathlib import Path
from math import isqrt
from fractions import Fraction as F
if not __debug__:raise RuntimeError('Please run without -O.')
ROOT=Path(__file__).resolve().parent
def rows(name):
    path=ROOT/name
    if not path.exists():path=ROOT/'evidence'/name
    with path.open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):yield r
def ints(name):
    return [tuple(map(int,x.values())) for x in rows(name)]
T=10**12
C=2285272062241
def verify():
    axis=sorted(ints('axis.csv'),key=lambda x:(x[6],x[0],x[1]))
    assert sum(hi-lo+1 for p,lo,hi,*_ in axis)==154283
    last={}
    for p,a,b,m,dl,du,rl,ru in sorted(axis):
        assert last.get(p,-1)<a<=b and m<=2160 and dl<=du<=10*T and rl<=ru
        last[p]=b
    out=[];count=Counter();j=0;cur=axis[0][1];calls=0
    second=iter(rows('profile_exclusions.csv'))
    for x in rows('profile_axis_1780_8030_1_2285272062241.csv'):
        p,a,b=map(int,[x['v6'],x['qlo'],x['qhi']]);status=x['status']
        n,e,k,m,d,s,l,h,cap=map(int,list(x.values())[4:])
        z=axis[j]
        assert p==z[0] and cur==a<=b<=z[2] and cap==C
        count[status]+=b-a+1;calls+=n
        if status.startswith('base'):
            assert (a,b,m,l,h)==(z[1],z[2],z[3],z[6],z[7]) and n==0
            assert {'baseM':m>1780,'baseD':z[4]>8030000000000,'baseR':l>C}[status]
        else:
            assert 1<=n<=6001 and 7000<=e<=13000 and 0<=k<=3999
            k0=isqrt(s//6000000000)
            k0+=int(6000000000*k0*k0<s)
            assert l==max(0,k0-11) and h==k0+10
            if status=='pass':
                assert n==6001 and k==3999 and m<=1780 and d+100000<=8030000000000000 and h<=C
                out.append((p,a,b,n,m,(d-100000)//1000,(d+100999)//1000,l,h))
            else:
                assert {'cutM':m>1780,'cutD':d-100000>8030000000000000,
                    'cutR':k==3999 and s>6000*(C*1000+10000)**2}[status]
                for q in range(a,b+1):
                    t=next(second)
                    assert t['why']==status
                    assert tuple(int(t[j]) for j in ('p','q','e','k','M'))==(p,q,e,k,m)
                    dlo,dhi,rlo,rhi=map(int,[t['Dlo_nV'],t['Dhi_nV'],t['Rlo_nA'],t['Rhi_nA']])
                    assert dlo*10**6<=d+100000 and dhi*10**6>=d-100000
                    assert rlo*1000<=h and rhi*1000>=l
                    assert {'cutM':m>1780,'cutD':dlo>8030000000,'cutR':rlo*1000>C}[status]
        cur=b+1
        if b==z[2]:
            j+=1
            if j<len(axis):cur=axis[j][1]
    assert j==len(axis) and next(second,None) is None and sum(count.values())==154283
    assert out==ints('profile.csv') and len(out)==5 and calls==112835
    print("Validated exclusions:",dict(count))
    table={}
    for p,a,b,n,m,dl,du,l,h in out:
        assert a==b
        table[p,a]=m,dl,du,l,h
    assert len(table)==5
    a=table[999765,7326];b=table[888680,7102];g=table[1050000,7321]
    assert a[0]==1774 and b[0]==1773 and g[0]==1780
    assert b[4]<a[3] and g[4]<a[3]
    assert g[2]<a[1]<=a[2]<8*T<b[1]<=b[2]<=8030*10**9
    # Every competitor with strictly smaller cost either needs >=1780
    # turn-ons or needs at least the voltage limit required by b.
    for other in table.values():
        if other not in [a,b]:assert other[0]>=1780 and other[4]<a[3]
    print("Global unique-winner condition for this code on the given slices and grid:")
    print("1774 <= B <= 1779, D0 <= D < D1, r>=R0 or r omitted.")
    print("D0 in",a[1:3],"pV; D1 in",b[1:3],"pV; R0 in",a[3:5],"pA.")
    return table
if __name__=='__main__':verify()
