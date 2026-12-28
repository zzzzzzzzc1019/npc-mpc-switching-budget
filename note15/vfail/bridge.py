"""Branch on all possible best actions inside sub-attounit gaps (Python 3.10+)."""
import csv,sys
sys.dont_write_bytecode=True
from prove import run as strict,here,q,U,target,d,F
from pathlib import Path
def check(e5,lo,hi):
    total=[0]
    for m in d.snap['on']:total.append(total[-1]+m)
    jobs=[(d.x0,d.h0,d.s0,30,total)]
    split=[];proof=[]
    while jobs:
        x,h,s,k,counts=jobs.pop()
        while k<4000:
            e,g,r=d.sources()[k-30]
            row=d.cells(x,h,s,e,g,r)
            # Admit every action whose lower cost is not beaten by any
            # competitor's upper cost uniformly on this tiny interval.
            cand=[]
            for j,n,L,_,z,_ in row:
                beaten=False
                for a,m,_,I,_,Z in row:
                    if a==j:continue
                    if ((L-I)+(n-m)*q)*U+min(lo*(z-Z),hi*(z-Z))>0:
                        beaten=True;break
                if not beaten:cand.append((j,n//d.SS))
            assert cand
            if len(cand)>1:
                split.append(str(k)+'/'+'-'.join(str(j) for j,_ in cand))
                assert len(split)<8
            x,h=d.step(x,h,s,e,F(e5,10))
            for j,n in cand[1:]:
                num=counts[-1]+n
                if num-counts[max(0,k-1999)]>1777:proof.append(k)
                else:jobs.append((x,h,j,k+1,counts+[num]))
            s,n=cand[0]
            counts.append(counts[-1]+n)
            if counts[-1]-counts[max(0,k-1999)]>1777:
                proof.append(k);break
            k+=1
        else:raise AssertionError(('no early failure',lo,hi,e5))
    assert len(proof)>0
    return '|'.join(split),'|'.join(map(str,proof))
def run():
    with (here/'bounds.csv').open() as f:
        rows=[tuple(map(int,list(r.values()))) for r in csv.DictReader(f)]
    a,b=target;chain=[];gaps=[]
    while a<b:
        avail=[z for z in rows if z[0]<=a<z[1]]
        if avail:
            z=max(avail,key=lambda z:z[1]);chain.append(z);a=z[1]
        else:
            right=min((z[0] for z in rows if z[0]>a),default=b)
            assert right-a<=10,(a,right)
            gap=(a,right,chain[-1][2]);print(gap,flush=True)
            gaps.append(gap+check(gap[2],a,right))
            a=right
    with (here/'bridges.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('lo18 hi18 e5 branch_at_ids exceeded_at'.split());w.writerows(gaps)
    with (here/'chain.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('lo18 hi18 e5 v18 k M'.split());w.writerows(chain)
    print(len(chain),len(gaps),sorted(set(t[2] for t in chain)))
if __name__=='__main__':
    if '--cached' not in sys.argv:strict()
    run()
