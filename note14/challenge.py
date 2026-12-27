"""Stress the single v=.8 E3 witness without changing its code."""
from stress import *
from reserve import q4
def make(folder):
    folder.mkdir(parents=True,exist_ok=True)
    key=('E',80,9300)
    sites=sorted(set(range(7000,13001,10))|set(q4)|{12920})
    for j,e in enumerate(sites):
        file=folder/str(e)
        if file.exists():continue
        row=run(*key,F(e,10),stop=False)
        with file.with_suffix('.part').open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerow((*row[:3],e,*row[4:]))
        file.with_suffix('.part').replace(file)
        if j%100==0:print(j,flush=True)
    with (here/'challenge.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(hdr)
        w.writerows(next(csv.reader([(folder/str(e)).read_text()])) for e in sites)
def verify():
    sites=sorted(set(range(7000,13001,10))|set(q4)|{12920})
    with (here/'challenge.csv').open() as f:
        r=csv.reader(f);assert next(r)==hdr
        t=[tuple(v if j in (0,5) else int(v) for j,v in enumerate(row)) for row in r]
    assert len(t)==608 and [row[3] for row in t]==sites
    for m,n,q,e,k,flag,M,d,l,h,g,y,j in t:
        assert (m,n,q)==('E',80,9300) and k==3999 and l<=h<=l+1 and g<=y<=g+1 and y<=9300*10**9
        assert flag==('M' if M>1777 else '')+('V' if d>8*10**9 else '')
    for label,T in [('62',[r for r in t if r[3] in {10*e for e in gsets['62']}]),('601',[r for r in t if r[3]%10==0]),('608',t)]:
        print(label,len(T),'M,D,union,RMSE>2.31',sum('M' in r[5] for r in T),sum('V' in r[5] for r in T),sum(bool(r[5]) for r in T),sum(r[8]>231**2*10**8 for r in T))
        print('peaks',max((r[6],r[3]) for r in T),max((r[7]/1e9,r[3]) for r in T),max((math.sqrt(r[9]/1e12),r[3]) for r in T))
    print([(r[3],r[5]) for r in t if r[5]][:10])
if __name__=='__main__':
    if len(sys.argv)>1:make(Path(sys.argv[1]))
    verify()
