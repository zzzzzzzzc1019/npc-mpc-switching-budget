"""Fixed q=7368: all nonnegative v, directed outer cover and a common lower bound.

--joint additionally verifies the reference point in the 6000 other plants.
--smoke tests the compiled kernel. --rebuild FILE regenerates all 51 passes.
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction as F
import gzip
from hashlib import sha256
import io
from pathlib import Path
import subprocess
import sys
import tempfile

if not __debug__:
    raise SystemExit('Keep Python assertions enabled.')
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'axis'))
import axis

N=10**16
U=5097861546049
Q=7368
SEQ=(7000,12943,7048,12980,7008,7037,7025,7001,7053,7044,7023,7080,7040,
     7052,7026,7018,7020,7036,7050,7060,7010,7005,7070,12971,7003,7014,
     7032,7006,12912,7015,7007,7034,7038,7029,12915,12925,12920,12960,
     12910,7046,7009,7042,7013,7019,7002,7041,12944,12945,12942,12973)
FINAL=[(10618620356640532,10622241075956241),
       (10628967909202128,10636198476814217)]
BLOCKS=(('direct',8*N,SEQ,15000000),('inverse',N//8,(7048,),10000000))
SHA='f10b9da43d6c710b93c8f0b4ab15dc48b3082392269d95e7bcf37daa08d7926a'


def kernel(work,source):
    """Use the published axis implementation, overriding only two constants."""
    text=(axis.HERE/'AxisSweep.cs').read_text(encoding='utf8')
    for old,new in [('const int q=7423;',f'const int q={Q};'),
                    ('B target=5131853413636L*scale;',f'B target={U}L*scale;')]:
        assert text.count(old)==1,old
        text=text.replace(old,new)
    (work/'AxisSweep.cs').write_text(text,encoding='utf8')
    (work/'pass.ps1').write_bytes((axis.HERE/'pass.ps1').read_bytes())
    (work/'source.txt').write_bytes(source)


def run_one(work,base,e,cap,inverse):
    with (work/'spans.csv').open('w',encoding='ascii',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(base)
    subprocess.run(['pwsh','-NoProfile','-NonInteractive','-File',str(work/'pass.ps1'),
                    '-Work',str(work),'-E4',str(e),'-Cap',str(cap),
                    '-Inverse',str(int(inverse))],check=True)
    p=work/'rows.csv'
    with p.open(encoding='utf-8-sig',newline='') as f:
        it=csv.reader(f)
        assert next(it)==axis.HEADER[3:]
        rows=list(it)
    p.unlink()
    return rows


def step(base,rows):
    assert base and rows
    total,survive=[],[]
    for l,h,k,r,m,d,t in rows:
        l,h,k,m,d,t=map(int,(l,h,k,m,d,t))
        assert base[0][0]<=l<=h<=base[-1][1] and 30<=k<=3999
        assert min(m,d,t)>=0
        total.append((l,h))
        if r=='S':
            assert k==3999 and m<=1777 and d<=8*10**9 and t<=U
            survive.append((l,h))
        else:
            # Every rejected leaf clears the limit even after flooring. No '?'.
            assert r in ('R','V','M')
            assert {'R':t-U,'V':d-8*10**9,'M':m-1777}[r]>0
    assert axis.clip(base,total)==base
    return axis.clip(base,survive)


def walk(work=None,rebuild=False):
    archive={}
    if not rebuild:
        buf=gzip.decompress((HERE/'switch.csv.gz').read_bytes())
        assert sha256(buf).hexdigest()==SHA
        it=csv.reader(io.StringIO(buf.decode('ascii')))
        assert next(it)==axis.HEADER
        for name,idx,e,*row in it:
            archive.setdefault((name,int(idx),int(e)),[]).append(row)
    out=io.StringIO(newline='')
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(axis.HEADER)
    idx=n=0
    hull=[(FINAL[0][0],FINAL[1][1])]
    gap_cuts=[]
    for tag,right,seq,cap in BLOCKS:
        base=[(0,right)]
        counts=Counter()
        sizes=[]
        inv=(tag=='inverse')
        for e in seq:
            idx+=1
            key=tag,idx,e
            assert 7000<=e<=13000
            if rebuild:
                print('Regenerating',key,flush=True)
                rows=run_one(work,base,e,cap,inv)
            else:
                rows=archive.pop(key)
                if work and idx==50:
                    assert rows==run_one(work,base,e,cap,False)
                if work and inv:
                    # Exercise reciprocal initialization only, not evidence.
                    debug=run_one(work,base,e,8,True)
                    assert any(row[3]=='?' for row in debug)
            if e==7000:
                relevant=[z for z in rows if int(z[0])<=FINAL[-1][1] and int(z[1])>=FINAL[0][0]]
                assert len(relevant)==1 and relevant[0][3]=='S'
                assert int(relevant[0][0])<FINAL[0][0] and int(relevant[0][1])>FINAL[-1][1]
            writer.writerows([*key,*row] for row in rows)
            n+=len(rows)
            counts.update(z[3] for z in rows)
            base=step(base,rows)
            if not inv:
                retained=axis.clip(hull,base)
                if retained!=hull:
                    failed=[z for z in rows if z[3]!='S' and
                            axis.clip(hull,[(int(z[0]),int(z[1]))])]
                    assert len(failed)==1
                    z=failed[0]
                    gap_cuts.append((e,int(z[2]),z[3],int(z[4]),int(z[6]),retained))
                hull=retained
            sizes.append(len(base))
        assert base==([] if inv else FINAL)
        print(tag,'pieces',sizes,'leaves',dict(counts))
    assert BLOCKS[0][1]*BLOCKS[1][1]==N*N
    assert gap_cuts==[
        (7050,3950,'R',1624,5101916178170,[(FINAL[0][0],10622411196346321),FINAL[1]]),
        (12945,3261,'M',1778,818166682722,FINAL)]
    print('Interior cuts in order:',gap_cuts)
    assert (idx,n)==(51,5353) and not archive
    buf=out.getvalue().encode('ascii')
    assert sha256(buf).hexdigest()==SHA
    print('51 passes, 5353 leaves, 0 unresolved. SHA-256',SHA)
    tick=N//10**6
    limits=[((l+tick-1)//tick,h//tick) for l,h in FINAL]
    assert limits==[(1061863,1062224),(1062897,1063619)]
    print('Outer v6 ranges',limits,'total',sum(h-l+1 for l,h in limits))
    return buf


def replay():
    vertices=[(F(x,N),Q) for piece in FINAL for x in piece]
    a,cmd=axis.dc.replay(1063000,Q,7000,vertices,trace=True)
    assert len(cmd)==3970 and a[3:5]==[U-1,U] and a[-1]>0
    assert a[5:]==[1604,7799379090,14313501716]
    print('Directed replay at 7000: MSE12, M, D9, minimum gap x1e12',a[3:])


def incumbent():
    """Check the point v=1.063 against every possible branch of the joint table."""
    q0=1063000*(N//10**6)
    assert FINAL[1][0]<q0<FINAL[1][1]
    seen=set()
    with gzip.open(HERE/'joint.csv.gz','rt',encoding='ascii',newline='') as f:
        for row in csv.DictReader(f):
            e=int(row['e4'])
            assert 7001<=e<=13000
            if int(row['lo16'])<=q0<=int(row['hi16']):
                assert row['reason']=='S' and int(row['k'])==3999
                assert int(row['M'])<=1777 and int(row['absDLo9'])<=8*10**9
                assert int(row['mseLo12'])<=int(row['mseHi12'])<=U-1
                seen.add(e)
    assert seen==set(range(7001,13001))
    print('Reference v=1.063 attains the lower bound on all 6001 test plants.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=HERE.parents[1])
    ap.add_argument('--joint',action='store_true',help='Use the separate joint.csv.gz to check attainment')
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--smoke',action='store_true')
    mode.add_argument('--rebuild',type=Path,metavar='OUTPUT.csv.gz')
    args=ap.parse_args()
    source=axis.inputs(args.root.resolve())
    if args.smoke or args.rebuild:
        if args.rebuild and args.rebuild.exists():
            ap.error('Choose a new output path')
        folder=args.rebuild.resolve().parent if args.rebuild else HERE
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            work=Path(tmp)
            kernel(work,source)
            buf=walk(work,bool(args.rebuild))
        if args.rebuild:
            with args.rebuild.open('xb') as f:
                f.write(gzip.compress(buf,mtime=0))
    else:
        walk()
    replay()
    if args.joint:
        incumbent()
    print('PASS for the outer cover and common lower bound at q=7368.')


if __name__=='__main__':
    main()
