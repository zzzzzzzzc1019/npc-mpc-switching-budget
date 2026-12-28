"""Two v sections. Run from a clone. The compressed tables use ASCII LF."""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import argparse,csv,gzip,subprocess,sys,tempfile
if not __debug__:raise SystemExit('Do not turn off assertions')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'axis'),str(here.parent/'tube')]
import tube,axis
from edges import boundary
N=10**16
# q, upper enclosure of reference error in 10^-12 units, traversal cut, hull, first e4
cases={
    'bridge': (7392,5131853413636,5131853413635,10494950000000000,10503950000000000,7000),
    'joint':  (7368,5097861546049,5097861546049,10618620356640532,10636198476814217,7001)
}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',choices=sorted(cases))
    p.add_argument('--root',type=Path,default=here.parent.parent)
    p.add_argument('--collect',type=Path,help='development: check finished raw batch tables')
    for f in ('pack','rebuild','smoke'):p.add_argument('--'+f,action='store_true')
    a=p.parse_args()
    name=a.case;q,U,cost,lo,hi,first=cases[name]
    assert not a.pack or a.collect
    source=axis.inputs(a.root.resolve())
    tube.J=[(lo,hi)];tube.G=set(range(first,13001));tube.U=U
    file=here/(name+'.csv.gz')
    rows=tube.collect(a.collect) if a.collect else tube.read_data(gzip.decompress(file.read_bytes()))
    if name=='joint':
        ref,cmd=axis.dc.replay(1063000,7368,7000,[(F(lo,N),q),(F(hi,N),q)],trace=True)
        assert ref[3:5]==[U-1,U] and ref[-1]>0 and len(cmd)==3970
    else:
        with (tube.HERE/'grid.csv').open() as f:codes=[int(r['v6']) for r in csv.DictReader(f)]
        assert codes==list(range(lo//tube.TICK,hi//tube.TICK+1)) and len(codes)==901
    outer=tube.J;bad=[];n=0
    for e,seq in sorted(rows.items()):
        total=[];maybe=[]
        for l,h,k,r,m,d,x,y in seq:
            assert lo<=l<=h<=hi and 30<=k<=3999 and 0<=x<=y and min(d,m)>=0
            total.append((l,h));n+=1
            if r=='S':
                assert k==3999 and m<=1777 and d<=8*10**9 and y<=cost-1
                maybe.append((l,h))
            else:
                assert {'R':x-U,'V':d-8*10**9,'M':m-1777}[r]>0,(e,l,h,r)
                bad.append((l,h))
        assert axis.clip(tube.J,total)==tube.J
        outer=axis.clip(outer,maybe)
    inside=tube.complement(bad);outside=[(l,h,True,True) for l,h in outer]
    g=tube.grid(inside);f=tube.grid(outside)
    assert g==f and g and (1049945 if name=='bridge' else 1063000) in g
    if name=='bridge':assert 1050000 not in g
    assert len(inside)==len(outside)
    print(name,'checked',len(rows),'of',len(tube.G),'plants',n,'leaves',len(g),'v codes')
    lines=[f'# {name}　参数截面复核','',f'$q={q}$，共 {len(rows)} 个附加工况，{n} 条记录。']
    roots=[]
    for i,((a0,b0,lc,rc),(l,h,_,_)) in enumerate(zip(inside,outside)):
        assert l<=a0<b0<=h
        gg=tube.grid([inside[i]])
        print('inner',tube.pretty(inside[i]),'outer',tube.pretty(outside[i]),gg[:1],gg[-1:])
        assert gg
        lines+=['',f'第 {i+1} 段的内包为 {tube.pretty(inside[i])}，外包为 {tube.pretty(outside[i])}。百万分之一网格从 {gg[0]} 到 {gg[-1]}，含 {len(gg)} 个码。']
        for side,x,y,closed in [('left',l,a0,lc),('right',b0,h,rc)]:
            if x==y and closed:continue
            assert x<y
            active={e for e,seq in rows.items() for u,v,_,r,*_ in seq if r!='S' and u<=y and v>=x}
            assert len(active)==1,(i,x,y,active)
            e=next(iter(active))
            z=boundary(e,F(x,N),F(y,N),fixed=q,limit=U)
            assert (z['left'][0]=='S')==(side=='right')
            roots.append((i,side,z))
    print(*tube.root_lines(roots),sep='\n')
    if a.smoke or a.rebuild:
        with tempfile.TemporaryDirectory(dir=here) as td:
            wd=Path(td)
            (wd/'source.txt').write_bytes(source)
            (wd/'target.txt').write_text(f'{lo},{hi}\n',encoding='ascii')
            sample=sorted(rows) if a.rebuild else sorted(rows)[:3]
            assert sample==list(range(sample[0],sample[-1]+1))
            subprocess.run(['pwsh','-NoProfile','-File',str(here/'run.ps1'),str(wd),str(q),str(sample[0]),str(sample[-1]),str(cost)],check=True)
            assert tube.read_data((wd/'result.csv').read_bytes())=={e:rows[e] for e in sample}
    if a.collect and not a.pack:
        print('Provisional. No certificate written.');return
    assert set(rows)==tube.G
    assert len(roots)==2*len(inside)
    raw=tube.encode(rows)
    lines+=['','|边界|电感码|拍|左右动作|左右结果|同分动作|归属|真值包络|','|---|---|---|---|---|---|---|---|',*tube.root_lines(roots),
            '',f'对应 [{file.name}]({file.name})，解压后 SHA-256 为 {sha256(raw).hexdigest()}。']
    data='\n'.join(lines)+'\n'
    report=here/(name+'.md')
    if a.pack:
        with file.open('xb') as f:f.write(gzip.compress(raw,mtime=0))
        report.write_text(data,encoding='utf8')
    else:
        assert raw==gzip.decompress(file.read_bytes()) and report.read_text(encoding='utf8')==data
    print('PASS')
if __name__=='__main__':main()
