"""Bound the complete co-optimal set at fixed q=7423, v>=0.

--collect DIR reads completed CSV batches. --pack exports a complete set only.
--edges resolves isolated binary boundary exchanges with directed arithmetic.
--smoke also regenerates a small C# sample. See README.md for assumptions.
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
    raise SystemExit('Assertions required.')
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'axis'))
import axis
from edges import boundary

N = 10**16
TICK = 10**10
U = 5131853413636
G = set(range(7000,13001))-{7048}
J = [(10492768961842020,10504141650419674)]
HEADER = 'e4 lo16 hi16 k reason M absDLo9 mseLo12 mseHi12'.split()
assert axis.FINAL==J and axis.LIMIT==U and axis.N==N


def decimal(z,n=16):
    return f'{z//10**n}.{z%10**n:0{n}d}'


def pretty(interval):
    a,b,l,r=interval
    return ('[' if l else '(')+decimal(a)+', '+decimal(b)+(']' if r else ')')


def grid(intervals):
    codes=[]
    for a,b,lc,rc in intervals:
        first=(a+(not lc)+TICK-1)//TICK
        last=(b-(not rc))//TICK
        codes.extend(range(first,last+1))
    assert codes==sorted(set(codes))
    return codes


def read_data(raw):
    result=defaultdict(list)
    it=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    assert next(it)==HEADER
    for e,l,h,k,r,m,d,a,b in it:
        e=int(e)
        assert e in G
        result[e].append((int(l),int(h),int(k),r,int(m),int(d),int(a),int(b)))
    return dict(result)


def collect(location):
    files=[location/'test.csv']+sorted(location.glob('batch*.csv'))
    rows={}
    for file in files:
        if not file.is_file():
            continue
        part=read_data(file.read_bytes())
        assert part and not (set(rows)&set(part)),f'Duplicate or empty batch {file.name}'
        rows.update(part)
    assert rows,'No completed batches'
    return rows


def encode(rows):
    out=io.StringIO(newline='')
    w=csv.writer(out,lineterminator='\n')
    w.writerow(HEADER)
    for e in sorted(rows):
        w.writerows((e,*r) for r in rows[e])
    return out.getvalue().encode('ascii')


def compute(work,source,first,last):
    (work/'source.txt').write_bytes(source)
    (work/'target.txt').write_text(f'{J[0][0]},{J[0][1]}\n',encoding='ascii')
    subprocess.run(['pwsh','-NoProfile','-NonInteractive','-File',str(HERE/'pass.ps1'),
                    '-Work',str(work),'-First',str(first),'-Last',str(last)],check=True)
    return read_data((work/'rows.csv').read_bytes())


def complement(forbidden):
    """J minus the union of closed failed or ambiguous leaves. End flags matter."""
    out=[]
    a,b=J[0]
    lc=True
    for l,h in axis.clip(J,forbidden):
        if a<l:
            out.append((a,l,lc,False))
        a=h
        lc=False
    if a<b:
        out.append((a,b,lc,True))
    return out


def classify(rows):
    assert set(rows)<=G
    outer=J
    excluded=[]
    changes=[]
    counts=Counter()
    for e in sorted(rows):
        total,maybe=[],[]
        for l,h,k,r,m,d,low,high in rows[e]:
            assert J[0][0]<=l<=h<=J[0][1] and 30<=k<=3999
            assert min(m,d,low)>=0 and low<=high and r in ('S','M','V','R','?')
            counts[r]+=1
            total.append((l,h))
            if r=='S':
                # Every preceding hard constraint is checked inside TubeCheck.cs.
                assert k==3999 and m<=1777 and d<=8*10**9 and high<=U-1
            elif r=='M':
                assert m>1777
            elif r=='V':
                assert d>8*10**9
            elif r=='R':
                assert low>U
            if r!='S':
                excluded.append((l,h))
            if r in ('S','?'):
                maybe.append((l,h))
        assert axis.clip(J,total)==J,(e,'uncovered input')
        prev=outer
        outer=axis.clip(outer,maybe)
        if prev!=outer:
            changes.append(e)
    outside=[(a,b,True,True) for a,b in outer]
    inside=complement(excluded)
    assert all(any(l<=a<=b<=r for l,r in outer) for a,b,_,_ in inside)
    assert set(grid(inside))<=set(grid(outside))
    assert 1050000 in grid(outside)
    return inside,outside,changes,counts


def isolate(rows,inside,outside):
    """Only isolate a boundary if all other plant codes are certified safe there."""
    assert len(inside)==len(outside) and inside
    roots=[]
    for i,((a,b,lc,rc),(l,h,_,_)) in enumerate(zip(inside,outside)):
        assert l<=a<b<=h
        for side,lo,hi,closed in [('left',l,a,lc),('right',b,h,rc)]:
            if lo==hi and closed:
                continue
            assert lo<hi,(i,side,'no bracket')
            active={e for e,seq in rows.items() for u,v,_,r,*_ in seq
                    if r!='S' and u<=hi and v>=lo}
            assert len(active)==1,(i,side,'not one active plant',active)
            e=next(iter(active))
            z=boundary(e,F(lo,N),F(hi,N))
            assert (z['left'][0]=='S')==(side=='right')
            roots.append((i,side,z))
    return roots


def root_lines(roots):
    lines=[]
    for i,side,z in roots:
        a,b=z['lower'],z['upper']
        l=decimal(a.numerator*10**28//a.denominator,28)
        r=decimal(-(-b.numerator*10**28//b.denominator),28)
        name='左端' if side=='left' else '右端'
        incl='取等' if z['included'] else '不取等'
        lines.append(f"| {i+1} {name} | {z['e']} | {z['k']} | {z['left_cmd']} / {z['right_cmd']} "
                     f"| {z['left'][0]} / {z['right'][0]} | {z['tie']} | {incl} | [{l}, {r}] |")
    return lines


def grid_bytes(codes):
    buf=io.StringIO(newline='')
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['v6','lambda_v','q','lambda_sw','minMSELo12','minMSEHi12'])
    w.writerows((k,decimal(k,6),7423,'0.007423',U-1,U) for k in codes)
    return buf.getvalue().encode('ascii')


def report(rows,inside,outside,changes,counts,roots,checksum):
    """Only for a completed grid, after the parent axis check."""
    assert set(rows)==G
    low,high=grid(inside),grid(outside)
    lines=['# 共最优集复核结果','',
           '固定 $q=7423$，适用范围及证明见[本目录说明](README.md)。',
           f'7048 的共同最坏轨迹单独验证，其余 {len(rows)} 个工况共 {sum(counts.values())} 条叶记录。',
           '', '| S | M | V | R | ? |','|---:|---:|---:|---:|---:|',
           '| '+' | '.join(str(counts[s]) for s in ('S','M','V','R','?'))+' |','',
           '按电感码递增次序，实际收紧外包的电感码为 '+', '.join(map(str,changes))+'。',
           '', '## 内包与外包','',
           '下列区间内每个实数参数均最优。','']
    lines += ['- '+pretty(t) for t in inside]
    lines += ['', '所有最优点位于下列闭区间之并中。','']
    lines += ['- '+pretty(t) for t in outside]
    if roots is not None:
        lines += ['', '## 有向核复算边界','',
                  '每个列出的真端点由分歧拍两条命令的分数相等式定义。末列是向外舍入的包络。',
                  '左、右按中点权重递增方向排列。等号归属由编号较小的命令决定。','',
                  '| 区间与端点 | 电感码 | 分歧拍 | 左 / 右命令 | 左 / 右状态 | 同分命令 | 端点归属 | 真端点包络 |',
                  '|---|---:|---:|---|---|---:|---|---|',*root_lines(roots)]
    lines += ['', '## 百万分之一网格','']
    if low==high:
        lines += [f'内外包在步长 $10^{{-6}}$、起点 0 的网格上均给出 {len(low)} 个相同的最优点。',
                  f'完整清单见 [grid.csv](grid.csv)。最小码为 {low[0]}，最大码为 {low[-1]}。']
        if len(low)==low[-1]-low[0]+1:
            lines.append('最小码至最大码之间没有缺号。')
    else:
        lines += [f'已确定 {len(low)} 个最优点，另有 {len(high)-len(low)} 个未决码，不能输出完整清单。']
    lines += ['', '解压后的 [leaves.csv.gz](leaves.csv.gz) 使用 ASCII 和 LF，SHA-256 为','',
              '~~~text',checksum,'~~~','']
    return '\n'.join(lines).encode('utf-8')


def sample(rows,source):
    """A small compiled check and two independent point replays."""
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        part=compute(Path(tmp),source,7000,7000)
        assert part=={7000:rows[7000]}
    for e,v in [(7000,1050000),(7054,1049400)]:
        if e not in rows:
            continue
        q,_=axis.dc.replay(v,7423,e)
        at=[r for r in rows[e] if r[0]<=v*TICK<=r[1]]
        assert len(at)==1
        t=at[0]
        if t[3]=='S':
            assert t[6]<=q[3]<=q[4]<=t[7] and q[4]<=U-1
        else:
            assert t[3]=='R' and q[3]>=t[6]>U
        print('Sample',e,v,t[3],q[3:7])


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=HERE.parents[1])
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--collect',type=Path,help='Read test.csv and completed batch*.csv files')
    mode.add_argument('--rebuild',type=Path,help='Recompute all 6000 other plant codes and write a new archive')
    ap.add_argument('--pack',action='store_true',help='Write the release files for a complete run only')
    ap.add_argument('--edges',action='store_true',help='Resolve isolated exchanges at uncertain endpoints')
    ap.add_argument('--smoke',action='store_true',help='Run a small C# and directed Python check')
    args=ap.parse_args()
    if args.pack and not args.collect:
        ap.error('--pack requires --collect')
    source=axis.inputs(args.root.resolve())
    first,_=axis.walk(record=axis.HERE/'leaves.csv.gz')
    axis.incumbent()
    axis.final_interval(first)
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
    print('Outer',list(map(pretty,outer)),'grid codes',len(grid(outer)))
    print('Inner' if complete else 'Passing completed subset only',
          list(map(pretty,inner)),'grid codes',len(grid(inner)))
    if args.smoke:
        sample(rows,source)
    roots=isolate(rows,inner,outer) if args.edges else None
    if roots is not None:
        for i,side,z in roots:
            print('Endpoint',i+1,side,'plant',z['e'],'k',z['k'],'commands',
                  z['left_cmd'],z['right_cmd'],'included',z['included'])
    if not complete:
        print('INCOMPLETE. No all-scenario inner interval or complete grid list is asserted.')
        if args.pack or not args.collect:
            raise SystemExit(2)
        return
    buf=encode(rows)
    checksum=sha256(buf).hexdigest()
    summary=report(rows,inner,outer,changes,counts,roots,checksum)
    exact=grid(inner)==grid(outer)
    print('SHA-256',checksum,'exact grid',exact)
    if args.pack:
        assert exact,'Unresolved write codes. Do not publish an exact list.'
        files={'leaves.csv.gz':gzip.compress(buf,mtime=0),
               'grid.csv':grid_bytes(grid(inner)),'results.md':summary}
        for name,data in files.items():
            if (HERE/name).exists():
                if name.endswith('.gz'):
                    assert gzip.decompress((HERE/name).read_bytes())==buf,'Existing leaf table differs.'
                else:
                    assert (HERE/name).read_text(encoding='utf-8')==data.decode('utf-8'),f'Existing {name} differs.'
        for name,data in files.items():
            if not (HERE/name).exists():
                with (HERE/name).open('xb') as f:
                    f.write(data)
    elif not args.collect:
        assert gzip.decompress((HERE/'leaves.csv.gz').read_bytes())==buf
        assert exact and (HERE/'grid.csv').read_text(encoding='ascii')==grid_bytes(grid(inner)).decode('ascii')
        report_text=(HERE/'results.md').read_text(encoding='utf-8')
        assert checksum in report_text
        if args.edges:
            assert report_text==summary.decode('utf-8')
        if args.rebuild:
            with args.rebuild.open('xb') as f:
                f.write(gzip.compress(buf,mtime=0))
    print('PASS for the specified plant grid and fixed q=7423.')


if __name__=='__main__':
    main()
