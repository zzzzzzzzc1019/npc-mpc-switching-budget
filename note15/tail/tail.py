"""Replay the no-lock large-v exclusion. Python 3.10+ and (for the C# kernel) PowerShell 7."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import factorial,isqrt
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,json,subprocess,sys,re
if not __debug__:raise SystemExit("Use Python with assertions enabled.")
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
# In the public repository this file lives in note15/tail/.
ARCHIVE=next((p for p in (BASE.parent.parent,BASE.parent.parent/'npc-note5')
              if (p/'note11'/'orbit.py').is_file() and (p/'note6'/'seed.json').is_file()),None)
if ARCHIVE is None:raise SystemExit("Place this directory under note15/ next to the published note6 and note11.")
sys.path.insert(0,str(ARCHIVE/'note11'))
import orbit as o
D=10**70
SOURCE_SHA='ff8e4232c9114688fc079affd325e7ac9fdc0eadd81047540c92159847aaf93f'
EARLY={1000000:(7691,255,1,0,0),10000000:(6087,184,1,0,0)}
def verify_coefficients():
    # Independent of note11's Machin-series enclosure.
    decimals='141592653589793238462643383279502884197169399375105820974944592307816406286208998628'
    p=F('3.'+decimals);z=p+F(1,10**len(decimals))
    def part(x,count,parity):
        return sum((-1)**k*x**(2*k+parity)/factorial(2*k+parity) for k in range(count))
    # A decreasing alternating tail after the final term. pi is the sole root of sin in (3,4).
    assert part(p,60,1)>0 and part(z,61,1)<0
    a=p/1000;b=z/1000
    r=isqrt(3*D*D)
    assert o.C<=D*part(b,16,0)<=D*part(a,17,0)<=o.C+2
    assert o.S<=D*D*part(a,16,1)/(r+1)<=D*D*part(b,17,1)/r<=o.S+2
    assert 0<o.C<D and 0<o.S<D//500
def build():
    assert o.D==D
    verify_coefficients()
    data=json.loads((ARCHIVE/'note6'/'seed.json').read_text(encoding='utf8'))
    def real(x):return F(float.fromhex(x))
    def low(x):return (D*x.numerator)//x.denominator
    def center(key):
        vec=[real(x) for x in data[key]]
        return tuple(low(x-sum(vec)/3) for x in vec)
    v,w=real(data['upper']),real(data['lower'])
    assert o.V==low(v+w) and o.H==low(v-w)
    assert o.X==center('iabc') and o.E==center('D2_eabc') and o.I==center('iref')
    assert o.A==data['old']==10 and len(o.ON)==30 and o.ON==data['on'] and sum(o.ON)==23
    assert all(0<=n<=3 for n in o.ON)
    def rotate(v):
        assert max(map(abs,v))<100000*D
        return tuple((o.C*v[n]+o.S*(v[(n+2)%3]-v[(n+1)%3]))//D for n in range(3))
    records=[(D,o.V,*o.X,o.H,o.A,sum(o.ON))]
    e,r=o.E,rotate(o.I)
    bound=1
    def grow(b):return (1014*b+999)//1000+1000000
    for grid in o.sources():
        ne=rotate(e);r=rotate(r)
        assert grid[:3]==(e,ne,r)
        records.append((*e,*ne,*r))
        e=ne;bound=grow(bound)
    assert len(records)==3971 and 10*grow(bound)<D
    states=list(product((-1,0,1),repeat=3));assert o.states==states
    masks=[]
    for j,s in enumerate(states):
        zero=tuple(i for i,z in enumerate(s) if z==0)
        masks.append(() if len(zero)==3 else zero)
        pairs=[]
        for i,c in enumerate(states):
            diffs=[abs(a-b) for a,b in zip(s,c)]
            if max(diffs)<=1:pairs.append((i,sum(diffs)))
        assert pairs==o.allow[j] and 1<=len(pairs)<=27
        records.append((*s,masks.index(masks[j]),len(pairs),*(x for pair in pairs for x in pair)))
    text=''.join(' '.join(map(str,row))+'\r\n' for row in records).encode('ascii')
    assert len(records)==3998 and len(text)==2677043
    assert sha256(text).hexdigest()==SOURCE_SHA
    return text

def run(data,h,cap,end,log):
    assert h>0 and 1<=cap<=10000000 and 30<=end<=3999
    if log.exists():raise FileExistsError(log)
    with TemporaryDirectory(dir=BASE) as t:
        p=Path(t)/'input.txt';p.write_bytes(data)
        subprocess.run(['pwsh','-NoProfile','-File',str(BASE/'run.ps1'),str(p),str(h),
                        str(cap),str(end),str(log.resolve())],check=True)
    return parse(log,expected=h)

def parse(log,expected=None):
    text=log.read_text(encoding='utf-8-sig').splitlines()
    head=re.fullmatch(r'v>=(\d+); RMSE<=2\.27; lock=False',text[0])
    assert head,'Expected the no-lock checker'
    h=int(head[1]);assert h>0 and expected in (None,h)
    rec=[]
    for s in text[1:-1]:
        z=re.fullmatch(r'k=(\d+) visits=(\d+) alive=(\d+) V=(\d+) M=(\d+) R=(\d+) lock=0 time=\d+[\.,]\d+',s)
        assert z,s
        k,v,a,vd,m,r=map(int,z.groups())
        assert 30<=k<=3999
        if rec:
            p=rec[-1]
            assert k>p[0] and p[2]>0 and v>=p[1]+p[2] and vd>=p[3] and m>=p[4] and r>=p[5]
        if k<2000:assert r==0
        if k==100 and h in EARLY:assert (v,a,vd,m,r)==EARLY[h]
        rec.append((k,v,a,vd,m,r))
    assert rec and rec[0][0:2]==(30,1)
    if h in EARLY:assert rec[0]==(30,1,3,1,0,0)
    last=rec[-1][0]
    assert [x[0] for x in rec]==[k for k in range(30,last+1) if k in (30,1999,last) or k%100==0]
    excluded=(text[-1]=='ALL EXCLUDED v>='+str(h))
    assert excluded==(rec[-1][2]==0)
    assert excluded or text[-1]=='UNRESOLVED'
    return h,rec,excluded

def main():
    p=argparse.ArgumentParser(description=__doc__)
    actions=p.add_mutually_exclusive_group()
    actions.add_argument('--smoke',action='store_true',help='compare k=30 and k=100 at two cutoffs')
    actions.add_argument('--run',type=int,metavar='H',help='run v >= H, H a positive integer')
    actions.add_argument('--inspect',type=Path,help='read a finished log without rerunning the dynamics')
    actions.add_argument('--replay',type=Path,help='rerun a completed exclusion and compare all counters')
    p.add_argument('--compare-input',type=Path,nargs='+',metavar='FILE')
    p.add_argument('--max-live',type=int,default=100000)
    p.add_argument('--end',type=int,default=3999)
    p.add_argument('--log',type=Path,help='new file for --run')
    opt=p.parse_args()
    data=build();print('source bytes',len(data),'SHA256',SOURCE_SHA,flush=True)
    for old in opt.compare_input or []:
        assert data==old.read_bytes(),old
        print('Identical input:',old.name,flush=True)
    if opt.smoke:
        with TemporaryDirectory(dir=BASE) as tmp:
            for h in EARLY:
                _,rows,excluded=run(data,h,1000,100,Path(tmp)/(str(h)+'.log'))
                assert rows[-1][0]==100 and not excluded
        print('Both short runs agree. Sampler only, no tail exclusion.')
    elif opt.run is not None:
        if not opt.log:p.error('--run requires a new --log path')
        _,_,excluded=run(data,opt.run,opt.max_live,opt.end,opt.log)
        if not excluded:raise SystemExit('No exclusion proved by this run.')
    elif opt.inspect or opt.replay:
        h,rows,excluded=parse(opt.inspect or opt.replay)
        print('Recorded final counters',rows[-1], 'terminal exclusion:',excluded)
        if opt.replay:
            if not excluded:raise SystemExit('An unresolved record cannot certify exclusion.')
            with TemporaryDirectory(dir=BASE) as tmp:
                replica=run(data,h,opt.max_live,3999,Path(tmp)/'replica.log')
                assert replica==(h,rows,True)
            print('All recorded counters agree, independent of timing.')
        else:print('Log-format check only. No dynamics were recomputed.')
    else:print('Source check only. No dynamics were recomputed.')
if __name__=='__main__':main()
