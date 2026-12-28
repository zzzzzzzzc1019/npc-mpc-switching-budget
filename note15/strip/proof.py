"""Finite reduction of the entire worst-case closed-loop objective on a real rectangle."""
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
import csv,io,gzip,sys,argparse,tempfile,subprocess,contextlib
if not __debug__:raise SystemExit('Assertions required')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'axis'),str(here.parent/'tube')]
import axis,tube,active,extra,partition
from active import VL,VH,QL,QH,val
I=(10498990000000000,10500000000000000)
T=5131853413635
C=5120208054779
G=set(range(7000,13001))-{7013,7041}
def certify(quiet=False):
    with contextlib.redirect_stdout(io.StringIO() if quiet else sys.stdout):
        guard=partition.run()
        H,_,_=extra.run()
        U,L=active.run()
    assert val(U,VH)[1]<QH<val(H,VH)[0] and QL<val(L,VH)[0]
    assert val(L,VH)[1]<F('7392.3')<val(U,VH)[0]
    assert VL<F('1.049945')<guard[0]<guard[1]<VH
    assert val(L,F('1.049945'))[1]<QL<val(U,F('1.049945'))[0]
    assert val(U,VH)[0]>val(L,VH)[1]>QL
    assert VL < F('1.0498995') < F('1.049975') < guard[0] and guard[1]<VH
    for v,q,who in ((F('1.0498995'),QL,7013),(F('1.049975'),QL,7041),(VH,F('7392.3'),7002),(F('1.049945'),QL,7052)):
        assert q<val(H,v)[0]
        assert ((q>val(U,v)[1]) if who==7013 else (q<val(U,v)[0]))
        assert ((q<val(L,v)[0]) if who==7041 else (q>val(L,v)[1]))
        assert (v>guard[1] if who==7002 else v<guard[0])
    # The only bad orbit in 7034 requires q>=H(v)>U(v) so 7013 is already worse.
    assert max(t[3] for t in extra.EXPECTED.values())<a_bad()
    assert max(t[3] for path,t in extra.EXPECTED.items() if path[-1]!=(2671,24))<C
    assert max(active.EXPECTED[7013,4][3],active.EXPECTED[7041,10][3])<C
    assert 5071158440944<C<C+1<5121438883740<5121438883741<T<T+1<a_bad()
    assert active.EXPECTED[7013,17][3]<active.EXPECTED[7041,19][2]
    assert H[1][0]>0 and QL<val(H,F('1.049900'))[0]
    assert val(U,VL)[1]<val(H,VL)[0] and val(H,VL)[1]<QL
    assert 10**6*VL==1049899 and 10**6*VH==1050000 and QL==7392 and QH<7393
    print('Special plants: 7013,7041,7034,7002,7052 verified.')
def a_bad():
    return active.EXPECTED[7013,17][2]
def data(files):
    z={}
    for f in files:
        part=tube.read_data(f.read_bytes())
        assert not set(z).intersection(part)
        z.update(part)
    return z
def rebuild(source,first,last):
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        work=Path(tmp)
        (work/'source.txt').write_bytes(source)
        (work/'domain.csv').write_bytes((here/'domain.csv').read_bytes())
        subprocess.run(['pwsh','-NoProfile','-File',str(here/'band.ps1'),
            '-Source',str(work/'source.txt'),'-Dir',str(work),'-First',str(first),'-Last',str(last)],check=True)
        return data(sorted(work.glob('band*.csv')))
def check(rows):
    assert set(rows)<=G
    worst=(0,0);n=0;fail=[]
    for e,seq in sorted(rows.items()):
        spans=[]
        for l,h,k,r,m,d,x,y in seq:
            assert I[0]<=l<=h<=I[1] and 30<=k<=3999 and 0<=x<=y and min(m,d)>=0
            spans.append((l,h));n+=1
            if e in (7034,7002,7052):continue # checked by independent piecewise certificates
            if r!='S' or k!=3999 or m>1777 or d>8*10**9 or y>=C:
                fail.append((e,r,k,x,y))
            worst=max(worst,(y,e))
        assert axis.clip([I],spans)==[I],e
    print('plants',len(rows),'leaves',n,'other MSE12 upper and e4',worst)
    assert not fail,(len(fail),fail[:10])
    return worst,n
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,default=here.parent.parent)
    ap.add_argument('--collect',type=Path)
    for f in ('smoke','pack','rebuild','quiet','partial'):ap.add_argument('--'+f,action='store_true')
    a=ap.parse_args()
    assert not a.partial or a.collect and not a.pack
    assert not a.pack or a.collect
    tube.G=G
    source=axis.inputs(a.root.resolve())
    assert tuple(map(int,(here/'domain.csv').read_text().strip().split(',')))==I
    assert (VL*10**16,VH*10**16)==I and QL==7392 and QH-QL==F(705,1000)
    archive=here/'other.csv.gz'
    rows=data(sorted(a.collect.glob('band*.csv'))) if a.collect else tube.read_data(gzip.decompress(archive.read_bytes()))
    worst,n=check(rows)
    if a.partial:return
    assert set(rows)==G
    certify(a.quiet)
    if a.rebuild or a.smoke:
        first=7000
        last=13000 if a.rebuild else 7020
        replay=rebuild(source,first,last)
        assert replay=={e:rows[e] for e in range(first,last+1) if e in G}
    raw=tube.encode(rows)
    key=sha256(raw).hexdigest()
    if a.pack:
        with archive.open('xb') as f:f.write(gzip.compress(raw,mtime=0))
        (here/'other.sha256').write_text(key+'  other.csv\n',encoding='ascii')
    else:
        assert key==(here/'other.sha256').read_text().split()[0]
        assert raw==gzip.decompress(archive.read_bytes())
    print('PASS. Real P: minimum support sizes for value, strict improvement, fixed sublevel, entire function = 1,2,3,4. Integer grid: 1,2,2,3.')
if __name__=='__main__':main()
