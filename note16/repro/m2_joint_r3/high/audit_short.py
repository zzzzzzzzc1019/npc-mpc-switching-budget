"""Re-examine the exact integer conditions and 125-block table. Python 3.10+."""
import json, re, sys
from fractions import Fraction as F
from pathlib import Path
from math import isqrt
here=Path(__file__).resolve().parent
listing=here/'short_certificate.json'
if not __debug__: raise RuntimeError("Assertions are required")
def parameters():
    for lo,hi in [(150,166),(166,200),(200,250)]:
        for v in range(0,100,10):
            if (lo==150 and v in (20,30)) or (lo==166 and v==30):
                yield True,lo,hi,v,v+5
                yield True,lo,hi,v+5,v+10
            else:yield (lo==150 or (lo==166 and v>=20)),lo,hi,v,v+10
def import_rows():
    rows=[]
    for tight,q0,q1,v0,v1 in parameters():
        source=here/f"{'tight' if tight else 'cert'}_16_{v0}_{v1}_{q0}_{q1}.txt"
        summary,energy=source.read_text(encoding='utf-8-sig').splitlines()
        m=re.fullmatch(r"length=16 rates=([0-9,]+) v=(\d+)\.\.(\d+) q=(\d+)\.\.(\d+) nodes=(\d+) sum=(\d+)",summary)
        assert m and [int(a) for a in m.groups()[1:5]]==[v0,v1,q0,q1]
        rows.append(dict(tight=tight,q0=q0,q1=q1,v0=v0,v1=v1,
                         rates=[int(a) for a in m[1].split(',')], nodes=int(m[6]), sse=int(m[7]),
                         blocks=list(map(int,energy.split()))))
    return rows
def audit(rows,U):
    # Strict inequalities rounded against rational sqrt(2/3)<817/1000.
    a=F(10,9646);a0=F(1,1378);z=F(817,1000)
    assert z*z>F(2,3) and z/44<F('0.02')
    assert (F('2.1')+4*z)*a+F('0.0002')<F('0.006')
    assert F('0.3')*(F('0.006')+F('0.0004'))+F('0.0002')<=F('0.00212')
    assert F('0.00212')+F('0.0002')+a0*(F('0.1')*(21+F('0.3')*(42+F('0.315')))+4*z)<F('0.008')
    assert 8*a0*z+F('0.0004')<F('0.007')
    assert len(rows)==33
    threshold=6000*U*U
    assert 32538<threshold<32539
    for row,expected in zip(rows,parameters()):
        assert [row[k] for k in ('tight','q0','q1','v0','v1')]==list(expected)
        assert len(row['blocks'])==125
        assert all(0<16*t<=440 and isinstance(t,int) for t in row['rates'])
        assert set(row['blocks'])<={0}|{16*t for t in row['rates']}
        assert sum(row['blocks'])==row['sse']>threshold
    cursor=150
    print(f"Threshold {threshold} = {float(threshold):.11f}")
    for q in [150,166,200]:
        subset=[a for a in rows if a['q0']==q]
        assert q==cursor
        assert len(set(a['q1'] for a in subset))==1
        cursor=subset[0]['q1']
        edge=0
        for x in subset:
            assert x['v0']==edge and x['v1']>edge
            edge=x['v1']
        assert edge==100
        s=min(a['sse'] for a in subset)
        print(f"q=[{q},{cursor}] rows={len(subset)} min SSE>{s}, RMSE>{isqrt(s*10**18//6000)/10**9:.9f} A; nodes={sum(a['nodes'] for a in subset)}")
    assert cursor==250
    print("total nodes",sum(a['nodes'] for a in rows))
def halfperiod(rows,table):
    """Independent improvement. Mirror proven inequalities, then take a disjoint subset."""
    r=[tuple(map(int,s.split())) for s in table.read_text(encoding='ascii').splitlines()[1:]]
    assert len(r)==4002 and all(len(z)==3 for z in r)
    assert all(x==-y for a,b in zip(r[2002:3002],r[3002:4002]) for x,y in zip(a,b))
    for q in [150,166,200]:
        bounds=[]
        for row in rows:
            if row['q0']!=q:continue
            cost=[0]*2000
            for i,block in enumerate(row['blocks']):
                for offset in [-1000,0,1000]:
                    t=16*i+offset
                    if 0<=t<=1984:cost[t]=max(cost[t],block)
            dp=[0]*2001
            for t in range(2000):
                dp[t+1]=max(dp[t+1],dp[t])
                if t<=1984:dp[t+16]=max(dp[t+16],dp[t]+cost[t])
            assert dp[-1]>=row['sse']
            bounds.append(dp[-1])
        print(f"Mirror q0={q} lower SSE>{min(bounds)}, lower RMSE>{isqrt(min(bounds)*10**18//6000)/10**9:.9f} A")
if __name__=='__main__':
    args=sys.argv[1:]
    U=F(2328749103,10**9)
    if '--collect' in args:
        rows=import_rows()
        audit(rows,U)
        listing.write_text('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rows)+'\n]\n',encoding='ascii')
    else:
        rows=json.loads(listing.read_text(encoding='ascii'))
        audit(rows,U)
    if '--mirror' in args:halfperiod(rows,Path(args[args.index('--mirror')+1]))
