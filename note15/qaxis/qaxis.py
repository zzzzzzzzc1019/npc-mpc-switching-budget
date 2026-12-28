"""Audit the real and integer switching-weight axes at v=1.05.

Default: reuse the two supplied grid certificates and audit the stored leaves.
--smoke also compiles the kernel and reproduces the last two passes.
--rebuild FILE regenerates all leaves, without reading the supplied archive.
The full incumbent recomputations are separate. See README.md.
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit('Python assertions must be enabled.')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'axis'))
from axis import inputs, clip, incumbent, dc

P = 10**12             # one physical q unit in the integer interval file
N = 10**16             # x = q/10000 scale
V = F(21,20)
U0, U1 = 5131853413636, 5121438883741
A = (7391893381968364,7392704192403053)
C = (7422846195068599,7423487847510966)
J = (7392151108411752,7392704192403053)
SEQUENCE = (7000,12980,7048,7008,7037,7025,7001,7053,7044,7023,7080,7040,7052,
            7026,7018,7020,7036,7050,7060,7010,7005,7070,12971,7003,7014,7032,
            7006,12912,7015,7007,7034,7038,7029,12915,12925,12920,12960,12910,
            7046,7009,7042,7013,7019)
BLOCKS = (('wide',SEQUENCE,U0,15000000),('refine',(7002,7041),U1,200000))
HEADER = 'batch step e4 lo16 hi16 k reason M absDLo9 mseLo12'.split()
TABLE_HASH = '678f50f849933470e63ccb3d0d6920e12f1fe908ba78371a85e1324997f2ef73'


def reduce_step(base,rows,limit):
    """All published failed leaves clear the threshold even after flooring."""
    assert base and rows
    leaves,live = [],[]
    for l,h,k,why,m,d,t in rows:
        l,h,k,m,d,t = map(int,(l,h,k,m,d,t))
        assert base[0][0] <= l <= h <= base[-1][1] and 30 <= k <= 3999
        assert min(m,d,t) >= 0
        leaves.append((l,h))
        if why=='S':
            assert k==3999 and m<=1777 and d<=8*10**9 and t<=limit
            live.append((l,h))
        else:
            assert why in ('M','V','R')
            assert {'M':m-1777,'V':d-8*10**9,'R':t-limit}[why]>0
    assert clip(base,leaves)==base
    return clip(base,live)


def one_pass(work,base,e,cap,limit):
    with (work/'spans.csv').open('w',encoding='ascii',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(base)
    subprocess.run(['pwsh','-NoProfile','-NonInteractive','-File',str(HERE/'pass.ps1'),
                    '-Work',str(work),'-E4',str(e),'-Cap',str(cap),'-Limit',str(limit)],check=True)
    target = work/'rows.csv'
    with target.open(encoding='utf-8-sig',newline='') as f:
        rd = csv.reader(f)
        assert next(rd)==HEADER[3:]
        rows = list(rd)
    target.unlink()
    return rows


def walk(record=None,work=None,smoke=False):
    assert record is not None or work is not None
    replay = None
    if record is not None:
        raw = gzip.decompress(record.read_bytes())
        assert sha256(raw).hexdigest()==TABLE_HASH
        rd = csv.reader(io.StringIO(raw.decode('ascii')))
        assert next(rd)==HEADER
        replay = {}
        for name,step,e,*row in rd:
            replay.setdefault((name,int(step),int(e)),[]).append(row)
    out = io.StringIO(newline='')
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(HEADER)
    step = n = 0
    base = [(0,10*N)]
    for name,seq,limit,cap in BLOCKS:
        if name=='refine':
            assert base==[A,C]
            # The right-hand component is handled by the 7048 directed replay.
            base = base[:1]
        counts = Counter()
        sizes = []
        for e in seq:
            assert 7000<=e<=13000
            step += 1
            key = name,step,e
            if replay is None:
                print('Rebuilding',key,flush=True)
                rows = one_pass(work,base,e,cap,limit)
            else:
                rows = replay.pop(key)
                if smoke and name=='refine':
                    assert rows==one_pass(work,base,e,cap,limit)
            writer.writerows([*key,*r] for r in rows)
            n += len(rows)
            counts.update(r[3] for r in rows)
            base = reduce_step(base,rows,limit)
            sizes.append(len(base))
        assert base==([A,C] if name=='wide' else [J])
        print(name,'pieces',sizes,'leaves',dict(counts),'endpoints in q*10^12',base)
    assert not replay and (step,n)==(45,3234)
    buf = out.getvalue().encode('ascii')
    assert sha256(buf).hexdigest()==TABLE_HASH
    print('45 passes, 3234 leaves, 0 unresolved. SHA-256',TABLE_HASH)
    return buf


def tail():
    """Confirm the first latch at q=0 and eliminate q >= 18975 with e=7000."""
    row = dc.cells(dc.x0,dc.h0,dc.s0,*dc.sources()[0])
    hold = next(c for c in row if c[0]==dc.s0)
    assert dc.s0==10 and hold[1]==0
    others = [a for a in row if a[0]!=dc.s0]
    assert all(a[1]>0 for a in others)
    # dc.cells stores m*S^2 and 600*S^2-scaled enclosures for I and Z.
    lo = max((hold[2]-Ihi+V*(hold[4]-Zhi))/m for _,m,_,Ihi,_,Zhi in others)
    hi = max((hold[3]-Ilo+V*(hold[5]-Zlo))/m for _,m,Ilo,_,Zlo,_ in others)
    assert dc.scaled(lo)==18974714085845603 and dc.upper(hi)==18974714085845604
    assert lo<=hi<18975
    win = dc.select(row,dc.center(1050000,0))
    assert win[0]==14 and win[1]==2*dc.SS
    assert all((l-win[3])+V*(z-win[5])>0 for j,_,l,_,z,_ in row if j!=win[0])
    first = dc.step(dc.x0,dc.h0,dc.s0,dc.e0,7000)
    a,b = dc.step(*first,dc.s0,dc.sources()[0][1],7000)[1]
    assert a<=b<-8*dc.S
    print('Hold threshold x10^12',dc.scaled(lo),dc.upper(hi),
          'hold d at e=7000, k=32 x10^12',dc.scaled(F(a,dc.S)),dc.upper(F(b,dc.S)))


def grid_summaries():
    # B uses stored fast rows plus every uncertain replacement.
    incumbent()
    # A separate grid program records e in millionths, hence 7002 -> 700200.
    p = json.loads((HERE.parent/'mesh'/'fraction.json').read_text(encoding='utf8'))
    assert p['id']=='fraction' and p['inputs']==[1050000,7392300000000000,0,100,None]
    assert p['n']==6001 and p['bad_e6']==[] and p['peaks_e6']==[700200]
    assert p['maxM']==1771 and p['Dhi12']==7799379089644
    assert p['MSE_passing12']==[U1-1,U1]
    print('Fractional incumbent summary',p['n'],p['maxM'],p['Dhi12'],p['MSE_passing12'])


def integers(interval):
    l,h = interval
    return list(range((l+P-1)//P,h//P+1))


def compare():
    assert integers(A)==[7392] and integers(C)==[7423] and not integers(J)
    assert A[0]<=J[0]<7392300000000000<J[1]<=A[1]<C[0]<7423*P<C[1]
    for label,e,q,ends,limit in [('A',7002,F(73923,10),A,U1),
                                 ('C',7048,7423,C,U0),
                                 ('7392',7041,7392,(),5189054466523)]:
        verts = [(V,F(t,P)) for t in ends]
        ans,commands = dc.replay(1050000,q,e,verts,trace=True)
        assert len(commands)==3970 and ans[-1]>0
        assert ans[3:5]==[limit-1,limit]
        print('Directed replay',label,'e',e,'MSE12, M, D9, margin12',ans[3:])
    assert U1<U0-1 and U0<5189054466522
    print('Minimizer at real q=7392.3, no integer minimizer of the real problem.')
    print('Unique minimizer on nonnegative integers q=7423.')
    print('Integer minus real optimum x10^12',U0-1-U1,U0-(U1-1))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=HERE.parents[1],help='Root with note11/ and note6/')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--smoke',action='store_true',help='Also regenerate both refinement passes')
    mode.add_argument('--rebuild',type=Path,metavar='OUTPUT.csv.gz',help='Rebuild all 45 passes')
    args = ap.parse_args()
    source = inputs(args.root.resolve())
    tail()
    if args.rebuild:
        if args.rebuild.exists():
            ap.error('Choose a new output filename.')
        with tempfile.TemporaryDirectory(dir=args.rebuild.resolve().parent) as folder:
            work = Path(folder)
            (work/'source.txt').write_bytes(source)
            data = walk(work=work)
        with args.rebuild.open('xb') as f:
            f.write(gzip.compress(data,mtime=0))
    elif args.smoke:
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            work = Path(folder)
            (work/'source.txt').write_bytes(source)
            walk(HERE/'leaves.csv.gz',work=work,smoke=True)
        print('C# regeneration of 7002 and 7041 matched every refinement leaf.')
    else:
        walk(HERE/'leaves.csv.gz')
    grid_summaries()
    compare()
    print('PASS under the specified D2 model, finite grid and supplied grid summaries.')


if __name__=='__main__':
    main()
