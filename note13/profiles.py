"""Check nested grid diagnostics. All failures use the model's early exit.
Optionally replay the full set of raw interval comparisons by passing 'replay'.
"""
from tables import root,load,sys,gzip,csv,header
from tiers import validate
from physical import trace,F
from components import probes
if not __debug__:raise RuntimeError('Assertions required')
def inspect(n,q,power,filename,replay=False):
    if power==10000:
        samples=list(load(root/filename))
    else:
        assert power==100000
        with gzip.open(root/filename,'rt',encoding='ascii') as f:
            rows=csv.reader(f)
            assert next(rows)==' '.join(header).replace('ell10000','ell100000').split()
            samples=[tuple(x if not x or k==5 else int(x) for k,x in enumerate(z)) for z in rows]
    assert [z[2] for z in samples]==list(range(7*power//10,13*power//10+1))
    for z in samples:
        validate(z)
        assert (n,q)==z[:2]
        if replay:
            row=trace(F(n,100),F(z[2]*100,power),q,7800)
            assert row[:7]==z[3:],z
    if n==90 and q==7054:
        assert tuple(z[2] for z in samples if z[5])==probes
    for step in [power//100,power//1000,power//2000,power//5000,power//10000,1]:
        pts=[z for z in samples if z[2]%step==0]
        failed=[z for z in pts if z[5]]
        print('n q points fail',n,q,len(pts),len(failed),'first',[(z[2],z[4],z[5]) for z in failed[:10]])
        if not failed:
            print('max M, peak upper nV, MSE upper x1e12 and location',max(z[6] for z in pts),
                  max(z[7] for z in pts), max((z[9],z[2]) for z in pts))
        if step==1:break
if __name__=='__main__':
    inspect(90,7054,10000,'p04.csv.gz','replay' in sys.argv)
    inspect(105,7521,100000,'p05.csv.gz','replay' in sys.argv)
