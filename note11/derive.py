"""Derive a shareable four-class score table. Optional, private W01..03.mat required.
Call main(read, folder, dest) with a trusted MAT loader returning the D arrays.
The embedded reader interface uses numpy arrays indexed by k and phase.
"""
from fractions import Fraction as F
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from note6.verify import S,A,opts,step,rotate,add,diff,scale,times,total,enclose,gate
D=10**18
def center(row):
    xs=list(map(F,row))
    return [enclose(x-sum(xs)/3) for x in xs]
def row_at(d,k,v):
    u,l=F(d['D2_Vup'][k]),F(d['D2_Vdown'][k])
    V=enclose(u+l)
    s=A.index(tuple(d['D2_sold'][k]))
    e=center(d['D2_eabc'][k])
    ne=rotate(e)
    ref=rotate(rotate(center(d['iref'][k])))
    x,h=step(center(d['iabc'][k]),enclose(u-l),s,e,V)
    row=[]
    for a,m in opts[s]:
        y,z=step(x,h,a,ne,V)
        err=[diff(i,j) for i,j in zip(y,ref)]
        cost=add(total(times(b,b) for b in err),scale(times(z,z),v.numerator,v.denominator))
        row.append((a,m,cost))
    return row
def main(read,folder,dest):
    with dest.open('w',newline='',encoding='ascii') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('id,k,sold,cmd,ID0,F0,ID1,F1,ID2,F2,ID3,F3'.split(','))
        for n,(v,w) in enumerate([('0.4','0.005'),('0.8','0.006'),('1.5','0.008')],1):
            d=read(folder/f'W{n:02d}.mat')
            assert (d['lambda_v']==float(v)).all() and (d['lambda_sw']==float(w)).all()
            for k in range(4000):
                s,t=(A.index(tuple(d[key][k])) for key in ('D2_sold','D2_snext'))
                assert tuple(d['gNPC'][k])==gate(s) and tuple(d['gNPC'][k+1])==gate(t)
                row=row_at(d,k,F(v))
                a=[n,k,s,t]
                for m in range(4):
                    group=[(b,c,r) for r,j,(b,c) in row if m==j]
                    y=min(c for b,c,r in group)
                    possible=[r for b,c,r in group if b<=y]
                    # An unresolved within-class tie is kept as an unknown ID.
                    j=possible[0] if len(possible)==1 else -1
                    base=min(group)[0]//(10000*S//D)
                    assert y<=(base+1)*(10000*S//D)
                    a.extend([j,base])
                out.writerow(a)
            print('W',n,'done',flush=True)
if __name__=='__main__':
    from scipy.io import loadmat
    main(lambda p:loadmat(p,simplify_cells=True)['D'],Path(sys.argv[1]),Path(sys.argv[2]))
