"""Check the 901-point supplemental mesh. Uses exact i/10 as the millionth plant code."""
import csv,json,sys
from fractions import Fraction as F
from pathlib import Path
if not __debug__:raise RuntimeError('Enable assertions')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'mesh'))
from certify import precise,P
def run(v6,q10,save=False):
    path=base/f'local_{v6}_{q10}.json'
    results=[]
    for i in range(12962600,12963501):
        row=precise(F(i,10),v6,q10*(P//10),0)
        assert row[0]==F(i,10)
        results.append([i,*row[1:]])
        if i%100==0:print(i,flush=True)
    assert len(results)==901
    assert all(z[1]>1777 or z[3]<=8*P or z[2]>8*P for z in results)
    bad=[z[0] for z in results if z[1]>1777 or z[3]>8*P]
    result=dict(v6=v6,q10=q10,first=results[0][0],last=results[-1][0],
                n=len(results),bad_e7=bad,maxM=max(z[1] for z in results),
                Dhi12=max(z[3] for z in results),MSEhi12=max(z[5] for z in results))
    print(result,flush=True)
    if save:
        with path.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
    elif path.is_file():assert result==json.loads(path.read_text())
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),'--new' in sys.argv)
