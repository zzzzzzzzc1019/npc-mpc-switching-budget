"""Quick consistency checks on the public results. No model, network or writes."""
from pathlib import Path
import csv
import math
import sys
import hashlib
import subprocess

if not __debug__:
    raise RuntimeError('Enable assertions')
home = Path(__file__).resolve().parent
for line in (home/'SHA256SUMS').read_text(encoding='ascii').splitlines():
    digest, rel = line.split('  ',1)
    # The manifest uses Git blob text with LF, independent of checkout settings.
    data=(home/rel).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==digest, rel

def rows(rel):
    with (home/rel).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def run(rel):
    subprocess.run([sys.executable,'-B',str(home/rel)],cwd=home,check=True)

records={r['case']:r for r in rows('paired/summary.csv')}
assert len(records)==6
for row in records.values():
    assert int(row['passBase'])==(int(row['M'])<=1777 and float(row['D_V'])<=8)
    assert int(row['passWith148'])==(bool(int(row['passBase'])) and int(row['peakPerGate'])<=148)
assert records['E02']['totalOn']==records['W02']['totalOn']=='3428'
w=rows('paired/windows.csv')
assert len(w)==2001
for key in ('W02','E02'):
    z=[int(row[key]) for row in w]
    assert max(z)==int(records[key]['M'])
    assert math.isclose(z.index(max(z))/100,float(records[key]['peakWindowStart_ms']))
    assert z[0]+z[-1]==int(records[key]['totalOn'])
t=rows('paired/decision.csv')
assert [int(r['m']) for r in t]==[0,1,2,3]
f=[float(r['F']) for r in t]
assert f[1]-f[2]>f[0]-f[1]
assert min(range(4),key=lambda j:f[j]+.006*j/6)==0
assert next(j for j in range(4) if f[j]-min(f)<=.0014)==1
d=rows('paired/out.csv')
assert len(d)==455==len({(r['family'],r['record'],r['B']) for r in d})
assert all(int(r['E'])<=int(r['B'])<int(r['A'])<=int(r['F']) for r in d)
assert min(int(r['A'])-int(r['E']) for r in d)==12
assert min(int(r['F'])-int(r['A']) for r in d)==201
ph=rows('physical/phases.csv')
assert sorted(int(r['start_t']) for r in ph)==list(range(50))
assert min((int(r['Q_1e12']),int(r['start_t'])) for r in ph)==(394118622114486,36)
assert all(int(r['capped'])==0 for r in ph)
for h,n,bad in [(2000,28469,1),(4000,10988,0)]:
    en=rows('TAC_B1_K2/envelope%d.csv'%h)
    assert (int(en[-1]['paths']),int(en[-1]['fail']))==(n,bad)
    assert all(float(a['rho'])<float(b['rho']) and int(a['paths'])<=int(b['paths']) and
               float(a['max_R_A'])<=float(b['max_R_A']) for a,b in zip(en,en[1:]))
print('Archived tables agree. Checking proofs and short witnesses.',flush=True)
for name in ['physical/verify_floor.py','physical/check_small.py',
             'TAC_B1_K2/witness.py','TAC_B1_K2/orbit.py','TAC_B1_K2/jump.py',
             'TAC_B1_K2/tangent.py','TAC_B1_K2/audit_tree.py']:
    run(name)
print('PASS. Run the long searches separately to regenerate the enumeration totals.')
