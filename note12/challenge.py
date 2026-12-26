"""Counterexample-guided finite scenario minimax: one constant price per run.
No new MATLAB calls. A challenge row certifies every code from q through R.
"""
from physical import trace,root,F
from frontier import cases,values,choose,sqrt,inf,csv
import time,sys
order=[129,128,127,126,125,71,72,73,74,75]+[j for j in range(124,75,-1) if j!=100]
assert set(order)==set(range(70,131))-{70,100,130} and len(order)==58
def run(V,radii,out):
    oracle={};lower={};checks=[]; new=0
    for n in V:
        lower[n]=list(map(max,zip(*(values(f) for f in cases(n)))))
    path=root/out
    def add(z):
        n,q,ell,r,k,bad,m,ph,a,b,at=z
        w=inf if bad else b
        for i in range(q,r+1):
            key=n,i,ell
            assert key not in oracle or oracle[key]==w
            oracle[key]=w;lower[n][i-4000]=max(lower[n][i-4000],w)
        if not bad:checks.append((a,b))
    if path.exists():
        with path.open() as f:
            for z in list(csv.reader(f))[1:]:
                add([int(x) if x and j!=5 else x for j,x in enumerate(z)])
    else:path.write_text('v100,q,ell100,R,k,fail,M_sofar,peakHi_nV,mseLo_e12,mseHi_e12,splitAfter\n')
    with path.open('a',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        for rad in radii:
            it=0
            while True:
                t,n,c=choose(lower,rad)
                it+=1
                if t==inf:
                    print('none',rad,flush=True);break
                stop=False
                for ell in order:
                    for q in range(c-rad,c+rad+1):
                        if (n,q,ell) in oracle:continue
                        z=[n,q,ell,*trace(F(n,100),ell,q,7800)]
                        add(z);w.writerow(z);f.flush()
                        new+=1
                        if new%100==0:print(time.ctime(),rad,it,new,n,c,ell,flush=True)
                        if lower[n][q-4000]>t:stop=True;break
                    if stop:break
                if stop:continue
                assert all((n,q,e) in oracle for q in range(c-rad,c+rad+1) for e in order)
                assert max(lower[n][c-rad-4000:c+rad-3999])==t
                print('certified',list(V)[-1],rad,n,c,t,sqrt(t/1e12),'iterations',it,'new',new,flush=True)
                break
    # Rank comparisons using MSE bands. Require nonoverlap, or same bands
    # (multiple codes of one path). For independent repeats also check the
    # conservative lower/upper gap with check_bounds.py.
    bands=sorted(set(checks))
    assert all(x[1]<y[0] for x,y in zip(bands,bands[1:]))
if __name__=='__main__':
    v=range(30,151,5)
    if 'wait' in sys.argv:
        while not all(f.is_file() for n in v for f in cases(n)):time.sleep(30)
    run(v,[0,1,2,5,10],'challenges.csv')
