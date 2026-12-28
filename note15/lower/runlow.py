"""Direct (not reciprocal) coordinate, for all 0 <= v <= H / 1e6. Checked build."""
import sys,subprocess,tempfile
from pathlib import Path
if not __debug__:raise RuntimeError('enable assertions')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
lib=base.parent/'tail'
if not (lib/'tail.py').exists():lib=base.parent/'port_tail'
sys.path.insert(0,str(lib))
import tail
def kernel():
    code=(lib/'ProjectedTail.cs').read_text(encoding='utf8')
    for old,new,n in [
        ('// Necessary comparisons for v >= H','// Necessary comparisons for 0 <= v <= 1e-6 H',1),
        ('t=Sigma/v>0, Y=6*Sigma*DD*q/(600v)','t=Sigma*v>=0, Y=6*Sigma*DD*q/600',1),
        ('Outward division, excluding t=0 only if hi=0.','Outward division including zero.',1),
        ('hi.Sign>0 && lo<=hi','hi.Sign>=0 && lo<=hi',1),
        ('hi=(Sigma+H-1)/H','hi=(Sigma/1000000)*H',1),
        ('g.r.Insert(dz,di,dm)','g.r.Insert(di,dz,dm)',1),
        ('v>="','0<=10^6*v<="',2)]:
        assert code.count(old)==n,old
        code=code.replace(old,new)
    return code
def run(H,log,end=1999,cap=30000):
    assert 0<H<=10**6 and 30<=end<=1999 and cap>=1 and not log.exists()
    with tempfile.TemporaryDirectory(dir=base) as t:
        t=Path(t)
        (t/'source.txt').write_bytes(tail.build())
        (t/'ProjectedTail.cs').write_text(kernel(),encoding='utf8')
        (t/'run.ps1').write_bytes((lib/'run.ps1').read_bytes())
        subprocess.run(['pwsh','-NoProfile','-File',str(t/'run.ps1'),str(t/'source.txt'),str(H),
                        str(cap),str(end),str(log.resolve())],check=True)
    return log.read_text().splitlines()[-1]=='ALL EXCLUDED 0<=10^6*v<='+str(H)
if __name__=='__main__':
    success=run(int(sys.argv[1]),Path(sys.argv[2]),*map(int,sys.argv[3:]))
    if not success:raise SystemExit('Unresolved, no exclusion claimed.')
