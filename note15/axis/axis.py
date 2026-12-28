"""Fixed q=7423. See README.md for the scope of the lower and upper bounds.

Default: audit the supplied closed-interval pruning records and independently
check the surviving 7048 trajectory. --tube adds the 17 fallback scenarios.
--rebuild FILE runs the full four-block search and never reads leaves.csv.gz.
"""
import argparse
import csv
import gzip
import io
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

if not __debug__:
    raise SystemExit('Python assertions must be enabled.')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CF = HERE.parent / 'confirm'
sys.path.insert(0, str(CF))
import dualcheck as dc

N = 10**16
LIMIT = 5131853413636
PREFIX = (7048,7008,7037,7025,7001,7000,7053,7044,7023,7080,7040,7052,7026,7018)
EXTRA = (7020,7036,7050,7060,7010,7005,7070,12971,7003,7014,7032,7006,12912,7015,7007,7034,7038)
BLOCKS = (
    ('low', 0, 3*N//10, (13000,), 3000000),
    ('s1', 3*N//10, 3*N//2, PREFIX+EXTRA, 10000000),
    ('s2', 3*N//2, 8074*N//1000, PREFIX, 20000000),
    ('high', 0, N//8, (7048,), 5000000),
)
FINAL = [(10492768961842020,10504141650419674)]
HEADER = 'batch step e4 lo16 hi16 k reason M absDLo9 mseLo12'.split()
SOURCE_HASH = '7d8ca06f9c5befcc38a8c84bcc2a939d7b29d08fe40f1bdc2aeeb9506bc3f853'
TABLE_HASH = '8052d197a443b02720861d39816d0684bfee676694bb5fa306b961fd3460558f'


def inputs(root):
    """Generate the original exact decimal centers; hash ASCII, LF only."""
    sys.path.insert(0, str(root/'note11'))
    import orbit as ob
    assert ob.D == 10**70 and len(ob.ON) == 30 and ob.P <= 8
    assert dc.snap['on'] == ob.ON and dc.s0 == ob.A
    assert dc.states == ob.states and dc.allow == ob.allow
    assert F(dc.snap['peak_prior']) <= F(7799379090,10**9)
    out = io.StringIO()
    print(ob.D,ob.V,*ob.X,ob.H,ob.A,*ob.ON,file=out)
    for e,ne,r,_ in ob.sources():
        print(*e,*ne,*r,file=out)
    for s,lst in enumerate(ob.allow):
        print(*ob.states[s],len(lst),*(u for pair in lst for u in pair),file=out)
    buf = out.getvalue().encode('ascii')
    assert sha256(buf).hexdigest() == SOURCE_HASH
    def mask(s):
        code = sum((x == 0) << k for k,x in enumerate(s))
        return 0 if code == 7 else code
    for s in ob.states:
        for t in ob.states:
            if mask(s) == mask(t):
                # Neutral current differences vanish on the zero-sum subspace.
                assert len({(x == 0)-(y == 0) for x,y in zip(s,t)}) == 1
    return buf


def clip(base,spans):
    """Intersect each input piece and leaf, then union closed overlaps."""
    out = []
    intervals = sorted(spans)
    for a,b in base:
        for l,h in intervals:
            if l > b:
                break
            if h < a:
                continue
            l,h = max(a,l),min(b,h)
            if out and l <= out[-1][1]:
                out[-1] = out[-1][0],max(h,out[-1][1])
            else:
                out.append((l,h))
    return out


def reduce_step(base,rows):
    """Reject any unresolved leaf in this particular published computation."""
    assert base and rows
    leaves,live = [],[]
    for l,h,k,why,m,d,t in rows:
        l,h,k,m,d,t = map(int,(l,h,k,m,d,t))
        assert base[0][0] <= l <= h <= base[-1][1] and 30 <= k <= 3999
        assert min(m,d,t) >= 0
        leaves.append((l,h))
        if why == 'S':
            assert k == 3999 and m <= 1777 and d <= 8*10**9 and t <= LIMIT
            live.append((l,h))
        else:
            # Every failed leaf in this dataset clears the limit even after
            # downward rounding. A future ambiguous export must be rechecked.
            assert why in ('M','V','R')
            assert {'M':m-1777,'V':d-8*10**9,'R':t-LIMIT}[why] > 0
    assert clip(base,leaves) == base
    return clip(base,live)


def single_pass(work,base,e,cap,inverse):
    """One pass of the checked C# kernel. All intermediate files are temporary."""
    with (work/'spans.csv').open('w',encoding='ascii',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(base)
    subprocess.run(['pwsh','-NoProfile','-NonInteractive','-File',str(HERE/'pass.ps1'),
                    '-Work',str(work),'-E4',str(e),'-Cap',str(cap),
                    '-Inverse',str(int(inverse))],check=True)
    target = work/'rows.csv'
    with target.open(encoding='utf-8-sig',newline='') as f:
        rd = csv.reader(f)
        assert next(rd) == HEADER[3:]
        rows = list(rd)
    target.unlink()
    return rows


def walk(record=None,work=None):
    """Read a complete archive or perform a search. These modes are disjoint."""
    assert (record is None) != (work is None)
    replay = None
    if record is not None:
        raw = gzip.decompress(record.read_bytes())
        assert sha256(raw).hexdigest() == TABLE_HASH
        rd = csv.reader(io.StringIO(raw.decode('ascii')))
        assert next(rd) == HEADER
        replay = {}
        for name,step,e,*row in rd:
            replay.setdefault((name,int(step),int(e)),[]).append(row)
    out = io.StringIO(newline='')
    writer = csv.writer(out,lineterminator='\n')
    writer.writerow(HEADER)
    step = n = 0
    first = None
    for name,left,right,seq,cap in BLOCKS:
        base = [(left,right)]
        count = Counter()
        sizes = []
        for e in seq:
            step += 1
            assert 7000 <= e <= 13000
            key = name,step,e
            if replay is None:
                print('Rebuilding',key,flush=True)
                rows = single_pass(work,base,e,cap,name=='high')
            else:
                rows = replay.pop(key)
            if name == 's1' and e == 7048:
                first = rows
            writer.writerows([*key,*r] for r in rows)
            n += len(rows)
            count.update(r[3] for r in rows)
            base = reduce_step(base,rows)
            sizes.append(len(base))
        assert base == (FINAL if name=='s1' else [])
        print(name, 'pieces',sizes,'leaves',dict(count))
    assert not replay and (step,n) == (47,7649) and first
    assert BLOCKS[0][2] == BLOCKS[1][1] and BLOCKS[1][2] == BLOCKS[2][1]
    assert BLOCKS[2][2]*BLOCKS[3][2] >= N*N
    buf = out.getvalue().encode('ascii')
    assert sha256(buf).hexdigest() == TABLE_HASH
    print('47 passes, 7649 leaves, 0 unresolved. SHA-256',TABLE_HASH)
    return first,buf


def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def incumbent():
    """Validate B using the completed fast grid and its fallback summaries."""
    raw = [x for x in table(CF/'sweep.csv') if x['pair']=='0']
    fallback = [x for x in table(CF/'slow.csv') if x['pair']=='0']
    slow = {int(x['e4']):x for x in fallback}
    assert len(slow) == len(fallback) == 17
    assert [int(x['e4']) for x in raw] == list(range(7000,13001))
    assert set(slow) == {int(x['e4']) for x in raw if x['status']=='check'}
    ms,ds,others = [],[],[]
    for x in raw:
        e = int(x['e4'])
        if e in slow:
            y = slow[e]
            k,m,d,s = map(int,(y['splitK'],y['maxM'],y['upperD9'],y['upperPrefix12']))
        else:
            assert x['status']=='same' and int(x['marginE14'])>1200000000
            k,m = int(x['k']),int(x['open'])
            d = max((int(x['dAbsE13'])+9999)//10000+20,7799379090)
            s = (int(x['ssE12'])+5999)//6000+52000000
        assert k==4000 and m<=1777 and d<=8*10**9
        ms.append(m)
        ds.append(d)
        if e==7048:
            assert s==LIMIT
        else:
            assert s<LIMIT-1
            others.append(s)
    print('B grid',len(raw),'fallback',len(slow),'maxM',max(ms),'D9 upper',max(ds),
          'worst other MSE12 upper',max(others))
    return slow


def final_interval(first):
    a,b = FINAL[0]
    assert a < 105*N//100 < b
    cover = [row for row in first if int(row[0])<=b and int(row[1])>=a]
    assert len(cover)==1 and cover[0][3]=='S'
    assert int(cover[0][0]) < a and int(cover[0][1]) > b
    # A conservative S leaf alone cannot certify a common trajectory.
    ans,commands = dc.replay(1050000,7423,7048,[(F(a,N),7423),(F(b,N),7423)],trace=True)
    assert len(commands)==3970 and ans[3:5]==[LIMIT-1,LIMIT] and ans[-1]>0
    print('7048 directed replay',ans,'command count',len(commands))


def tied_radius(slow):
    """Check the fast error budget with rationals and all fallback comparisons."""
    u = F(1,10**13)
    amp = F('1.000005')
    assert 8200*F('1.141')*amp**2+2*(amp+1)<9400
    assert 9402*u<F('1e-9') and (9400*u)**2<F('8e-9')**2*F(22,1378)
    a,b = F('1.1e-8'),F('1.8e-8')
    assert 3*(50+a)*a + F('1.05')*(28+b)*b + u < F('2.2e-6')
    assert (14+F('8e-9'))**2 < 197
    cut = (F('1.2e-5')-2*F('2.2e-6'))/197
    for e4 in slow:
        x,h,s = dc.x0,dc.h0,dc.s0
        for e,ne,r in dc.sources():
            rows = dc.cells(x,h,s,e,ne,r)
            a,m,Il,Ih,Zl,Zh = dc.select(rows,(20,21,7423*20))
            for j,w,L,U,z,t in rows:
                if j==a:
                    continue
                gap = (L-Ih)*20+(z-Zh)*21+(w-m)*7423*20
                slopes = 20*max(abs(z-Zh),abs(t-Zl))
                assert gap>0 and gap*cut.denominator >= slopes*cut.numerator
            x,h = dc.step(x,h,s,e,e4)
            s = a
    assert cut>F(38,10**9)
    print('Tied optimum includes [1.049999962, 1.050000038].')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=HERE.parents[1],help='Root with note11/ and note6/')
    parser.add_argument('--tube',action='store_true',help='Verify the common optimal inner interval')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--rebuild',metavar='OUTPUT.csv.gz',type=Path,help='Full regeneration, new file only')
    mode.add_argument('--smoke',action='store_true',help='Test both C# modes on small subsets')
    args = parser.parse_args()
    source = inputs(args.root.resolve())
    if args.rebuild:
        if args.rebuild.exists():
            parser.error('Choose a new output filename.')
        with tempfile.TemporaryDirectory(dir=args.rebuild.resolve().parent) as folder:
            work = Path(folder)
            (work/'source.txt').write_bytes(source)
            first,buf = walk(work=work)
        with args.rebuild.open('xb') as f:
            f.write(gzip.compress(buf,mtime=0))
    else:
        first,_ = walk(record=HERE/'leaves.csv.gz')
        if args.smoke:
            with tempfile.TemporaryDirectory(dir=HERE) as folder:
                work = Path(folder)
                (work/'source.txt').write_bytes(source)
                low = single_pass(work,[(0,3*N//10)],13000,3000000,False)
                assert len(low)==3 and not reduce_step([(0,3*N//10)],low)
                high = single_pass(work,[(0,N//8)],7048,8,True)
                assert any(r[3]=='?' for r in high)
                print('C# smoke check passed. The truncated test is not evidence.')
    slow = incumbent()
    final_interval(first)
    if args.tube:
        tied_radius(slow)
    print('PASS for fixed q=7423 in the specified D2 model and finite plant grid.')


if __name__=='__main__':
    main()
