"""Co-optimal real q at fixed v=1.05. Only complete input can yield a write table.

Use --collect DIR for committed batch*.csv files. Add --pack to make a release.
The default reads the published archive. --smoke compiles and reruns one plant.
"""
import argparse
from collections import Counter,defaultdict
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
    raise SystemExit('Enable Python assertions.')
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'qaxis'),str(HERE.parent/'tube')]
import qaxis as qa
from edges import boundary
from write_margin import analyze,dec,bounds

P=10**12
TICK=10**11
U=5121438883741
G=set(range(7000,13001))-{7002}
J=[(7392151108411752,7392704192403053)]
assert qa.J==J[0] and qa.U1==U and qa.P==P and qa.V==F(21,20)
HEADER='e4 lo16 hi16 k reason M absDLo9 mseLo12 mseHi12'.split()


def read_data(raw):
    grouped=defaultdict(list)
    it=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    assert next(it)==HEADER
    for e,l,h,k,r,m,d,a,b in it:
        e=int(e)
        assert e in G
        grouped[e].append((int(l),int(h),int(k),r,int(m),int(d),int(a),int(b)))
    return dict(grouped)


def collect(folder):
    rows={}
    for f in sorted(folder.glob('batch*.csv')):
        part=read_data(f.read_bytes())
        assert part and not set(rows).intersection(part),f'Empty or repeated plant in {f.name}'
        rows.update(part)
    assert rows,'No completed batch files'
    return rows


def encode(rows):
    out=io.StringIO(newline='')
    w=csv.writer(out,lineterminator='\n')
    w.writerow(HEADER)
    for e in sorted(rows):
        w.writerows((e,*row) for row in rows[e])
    return out.getvalue().encode('ascii')


def compute(work,source,first,last):
    (work/'source.txt').write_bytes(source)
    (work/'target.txt').write_text(f'{J[0][0]},{J[0][1]}\n',encoding='ascii')
    subprocess.run(['pwsh','-NoProfile','-NonInteractive','-File',str(HERE/'pass.ps1'),
                    '-Work',str(work),'-First',str(first),'-Last',str(last)],check=True)
    return read_data((work/'rows.csv').read_bytes())


def pretty(interval):
    a,b,l,r=interval
    return ('[' if l else '(')+dec(a)+', '+dec(b)+(']' if r else ')')


def grid(intervals):
    out=[]
    for a,b,lc,rc in intervals:
        first=(a+(not lc)+TICK-1)//TICK
        last=(b-(not rc))//TICK
        out.extend(range(first,last+1))
    assert out==sorted(set(out))
    return out


def classify(rows):
    outer=J
    bad=[]
    changes=[]
    counts=Counter()
    for e in sorted(rows):
        all_leaves,possible=[],[]
        for l,h,k,r,m,d,low,high in rows[e]:
            assert J[0][0]<=l<=h<=J[0][1] and 30<=k<=3999
            assert min(m,d,low)>=0 and low<=high and r in ('S','M','V','R','?')
            counts[r]+=1
            all_leaves.append((l,h))
            if r=='S':
                # Prior hard violations cannot reach S, and peak risk propagates.
                assert k==3999 and m<=1777 and d<=8*10**9 and high<=U-1
            elif r=='M':
                assert m>1777
            elif r=='V':
                assert d>8*10**9
            elif r=='R':
                assert low>U
            if r!='S':
                bad.append((l,h))
            if r in ('S','?'):
                possible.append((l,h))
        assert qa.clip(J,all_leaves)==J,(e,'uncovered parameter')
        old=outer
        outer=qa.clip(outer,possible)
        if old!=outer:
            changes.append(e)
    outside=[(l,h,True,True) for l,h in outer]
    inside=[]
    a,b=J[0]
    lc=True
    for l,h in qa.clip(J,bad):
        if a<l:
            inside.append((a,l,lc,False))
        a=h
        lc=False
    if a<b:
        inside.append((a,b,lc,True))
    assert all(any(l<=a<=b<=h for l,h in outer) for a,b,_,_ in inside)
    assert set(grid(inside))<=set(grid(outside)) and 73923 in grid(outside)
    return inside,outside,changes,counts


def isolate(rows,inner,outer):
    """Bracket both true boundaries of every component. Reject complex gaps."""
    assert len(inner)==len(outer) and inner
    roots=[]
    pieces=[]
    for i,((a,b,lc,rc),(l,h,_,_)) in enumerate(zip(inner,outer),1):
        assert l<=a<b<=h
        piece=[]
        for side,lo,hi,closed in [('left',l,a,lc),('right',b,h,rc)]:
            if lo==hi and closed:
                piece.append((F(lo,P),F(hi,P)))
                continue
            assert lo<hi,(i,side,'no bracket')
            active={e for e,seq in rows.items() for u,v,_,reason,*_ in seq
                    if reason!='S' and u<=hi and v>=lo}
            assert len(active)==1,(i,side,'not an isolated crossing',active)
            e=next(iter(active))
            z=boundary(e,F(lo,P),F(hi,P),axis='q',fixed=qa.V,limit=U)
            assert (z['left'][0]=='S')==(side=='right')
            roots.append((i,side,z))
            piece.append((z['lower'],z['upper']))
        pieces.append(tuple(piece))
    return pieces,roots


def report(rows,inside,outside,changes,counts,roots,checksum,margin):
    assert set(rows)==G and grid(inside)==grid(outside)
    lines=['# 开关权重共最优集与静态写入裕量','',
           '固定 $v=1.05$，符号、证据范围及推导见[本目录说明](README.md)。',
           f'工况 7002 的共同最坏轨迹单独复核。余下 {len(rows)} 个工况共 {sum(counts.values())} 条叶记录。',
           '', '| S | M | V | R | ? |','|---:|---:|---:|---:|---:|',
           '| '+' | '.join(str(counts[s]) for s in ('S','M','V','R','?'))+' |','']
    if changes:
        lines.append('按电感码递增次序，收紧原外包的电感码为 '+', '.join(map(str,changes))+'。')
    else:
        lines.append('附加工况未进一步收紧原闭外包。端点仍须单独判定。')
    lines+=['','## 内外包与真实端点','','下列区间内所有实数均最优。','']
    lines+=['- '+pretty(t) for t in inside]
    lines+=['','所有最优点均落在下列闭区间之并中。','']
    lines+=['- '+pretty(t) for t in outside]
    lines+=['','逐个分支用下表的精确根替换不确定端点。其余端点保持原闭端点。数值列以有向舍入给出根的包络。','',
            '| 分支与端点 | 电感码 | 分歧拍 | 左 / 右命令 | 左 / 右判定 | 同分命令 | 端点归属 | 根的包络 |',
            '|---|---:|---:|---|---|---:|---|---|']
    for i,side,z in roots:
        label='左端' if side=='left' else '右端'
        included='取等' if z['included'] else '不取等'
        root=bounds((z['lower'],z['upper']))
        lines.append(f"| {i} {label} | {z['e']} | {z['k']} | {z['left_cmd']} / {z['right_cmd']} "
                     f"| {z['left'][0]} / {z['right'][0]} | {z['tie']} | {included} | {root} |")
    lines+=['',f'内外包在起点 0、步长 0.1 的网格上给出相同的 {len(grid(inside))} 个最优码。完整数据见 [grid.csv](grid.csv)。',
            '',*margin,'','解压后的 [leaves.csv.gz](leaves.csv.gz) 使用 ASCII 和 LF。SHA-256 为','',
            '~~~text',checksum,'~~~','']
    return '\n'.join(lines).encode('utf-8')


def sample(rows,source):
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        check=compute(Path(tmp),source,7000,7000)
        assert check=={7000:rows[7000]}
    q=7392300000000000
    actual,_=qa.dc.replay(1050000,F(q,P),7000)
    leaves=[r for r in rows[7000] if r[0]<=q<=r[1]]
    assert len(leaves)==1
    t=leaves[0]
    assert t[3]=='S' and t[6]<=actual[3]<=actual[4]<=t[7]<U
    print('Sample e=7000, q=7392.3: MSE12, M, D9',actual[3:7])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=HERE.parents[1])
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--collect',type=Path,help='Read committed batch*.csv files')
    mode.add_argument('--rebuild',type=Path,help='Recompute all 6000 other plants and save a new archive')
    ap.add_argument('--pack',action='store_true',help='Publish local files only for full coverage')
    ap.add_argument('--edges',action='store_true',help='Also resolve edges in a partial batch')
    ap.add_argument('--smoke',action='store_true',help='Compile and rerun e=7000 for comparison')
    args=ap.parse_args()
    if args.pack and not args.collect:
        ap.error('--pack requires --collect')
    source=qa.inputs(args.root.resolve())
    qa.tail()
    qa.walk(record=qa.HERE/'leaves.csv.gz')
    qa.grid_summaries()
    qa.compare()
    if args.collect:
        rows=collect(args.collect)
    elif args.rebuild:
        if args.rebuild.exists():
            ap.error('Choose a new output path')
        with tempfile.TemporaryDirectory(dir=args.rebuild.resolve().parent) as tmp:
            rows=compute(Path(tmp),source,7000,13000)
    else:
        rows=read_data(gzip.decompress((HERE/'leaves.csv.gz').read_bytes()))
    inner,outer,changes,counts=classify(rows)
    complete=set(rows)==G
    print('Other scenarios',len(rows),'of 6000. Leaves',dict(counts),'narrowed by',changes)
    print('Outer',list(map(pretty,outer)),'q10 codes',grid(outer))
    print('Inner' if complete else 'Passing completed subset only',
          list(map(pretty,inner)),'q10 codes',grid(inner))
    if args.smoke:
        sample(rows,source)
    if complete or args.edges:
        pieces,roots=isolate(rows,inner,outer)
        for i,side,z in roots:
            print('Boundary',i,side,'e',z['e'],'k',z['k'],'commands',
                  z['left_cmd'],z['right_cmd'],'included',z['included'])
    if not complete:
        print('INCOMPLETE. No full-grid co-optimal interval or write recommendation is asserted.')
        if args.pack or not args.collect:
            raise SystemExit(2)
        return
    assert grid(inner)==grid(outer),'Unresolved decimal write code'
    buf=encode(rows)
    checksum=sha256(buf).hexdigest()
    code_data,margin=analyze(pieces,grid(inner))
    summary=report(rows,inner,outer,changes,counts,roots,checksum,margin)
    print('SHA-256',checksum,'optimal q10',grid(inner))
    files={'leaves.csv.gz':gzip.compress(buf,mtime=0),'grid.csv':code_data,'results.md':summary}
    for name,data in files.items():
        path=HERE/name
        if path.exists() or (not args.pack and not args.collect):
            if name.endswith('.gz'):
                assert gzip.decompress(path.read_bytes())==buf
            else:
                assert path.read_text(encoding='utf-8')==data.decode('utf-8'),name
    if args.pack:
        for name,data in files.items():
            if not (HERE/name).exists():
                with (HERE/name).open('xb') as f:
                    f.write(data)
    if args.rebuild:
        with args.rebuild.open('xb') as f:
            f.write(files['leaves.csv.gz'])
    print('PASS on specified D2 model, finite scenarios and supplied incumbent summaries.')


if __name__=='__main__':
    main()
