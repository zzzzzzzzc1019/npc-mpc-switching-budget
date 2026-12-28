"""D2: individual failure trajectories as a continuous v obstruction at q=7368."""
from pathlib import Path
from fractions import Fraction as F
import sys,csv
if not __debug__:raise RuntimeError('keep assertions')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'confirm'))
import dualcheck as d
q=7368
U=10**18
target=(1051*10**15,1075*10**15)
def witness(e5,v18):
    assert 70000<=e5<=130000
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for n in d.snap['on']:total.append(total[-1]+n)
    lo,hi=0,2*U
    for k,(e,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,g,r)
        a,m,_,I,_,Z=d.select(row,(U,v18,U*q))
        for j,n,L,_,z,_ in row:
            if j==a:continue
            base=(L-I)+(n-m)*q
            slope=z-Z
            assert base*U+v18*slope>0
            if slope>0:lo=max(lo,(-base*U)//slope+1)
            if slope<0:hi=min(hi,(base*U-1)//(-slope))
        assert lo<=v18<=hi
        total.append(total[-1]+m//d.SS)
        M=total[-1]-total[max(0,k-1999)]
        if M>1777:return (lo,hi,e5,v18,k,M)
        x,h=d.step(x,h,s,e,F(e5,10));s=a
    raise AssertionError((e5,v18))
def run():
    with (here/'seeds.csv').open() as g:
        rows=[witness(int(r['e5']),int(r['v18'])) for r in csv.DictReader(g)]
    a,b=target;chosen=[]
    with (here/'bounds.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('lo18 hi18 e5 v18 k M'.split());w.writerows(sorted(rows))
    while a<b:
        options=[z for z in rows if z[0]<=a<z[1]]
        if not options:
            print('gap',a,min((z[0] for z in rows if z[0]>a),default=b))
            return False
        z=max(options,key=lambda t:t[1]);chosen.append(z);a=z[1]
    print(len(rows),len(chosen),chosen[0][0],chosen[-1][1])
    with (here/'chain.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('lo18 hi18 e5 v18 k M'.split());w.writerows(chosen)
    return True
if __name__=='__main__':assert run()
