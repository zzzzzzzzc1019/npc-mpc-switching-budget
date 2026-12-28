"""Public smoke test. This checks artifacts and recomputes small critical parts.
It deliberately does not replay millions of simulations. Python 3.10+, no third-party package."""
import hashlib,csv,sys,json,subprocess,math,io
from pathlib import Path
if not __debug__:raise SystemExit('Keep assertions enabled')
root=Path(__file__).resolve().parent
def data(name):return json.loads((root/name).read_bytes())
def table(name):return list(csv.DictReader(io.StringIO((root/name).read_text(encoding='utf8'))))
def check():
    for line in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        dig,f=line.split('  ',1)
        b=(root/f).read_bytes()
        if not f.endswith('.gz'):b=b.replace(b'\r\n',b'\n')
        assert hashlib.sha256(b).hexdigest()==dig,f
    assert [int(t['v6']) for t in table('tube/grid.csv')]==list(range(1049495,1050396))
    assert [int(t['q10']) for t in table('qtube/grid.csv')]==list(range(73922,73928))
    for pair,val,M in [('v1049945_q7392',5120208054779,1771),('v1063000_q7368',5097861546048,1776)]:
        z=data('verifynew/'+pair+'/summary.json')
        assert z['n']==6001 and z['failed']==z['undecided']==0 and z['max_M']==M
        assert z['peak_D12'][1]<=8*10**12 and z['peak_MSE12']==[val,val+1]
        print(pair,'G4 maxM',M,'RMSE <',math.sqrt((val+1)/10**12)+1e-12,flush=True)
    for cmd in ['lower/head.py','tail/tail.py --inspect million.txt','mesh/final.py','check7/finish.py --fast']:
        f,*a=cmd.split();p=root/f
        subprocess.run([sys.executable,'-X','utf8','-B',p.name,*a],cwd=p.parent,check=True)
    print('Basic checks passed. See individual directories for independent numerical replays.')
if __name__=='__main__':check()
