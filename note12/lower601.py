"""Sparse lower witness for the 601-point problem. No claim of global optimality."""
from frontier import root,csv,values,cases,inf,sqrt,sys
from physical import F,trace
def audit(build=False,replay=False):
    path=root/('cover601.csv' if 'cover' in sys.argv else 'sparse601.csv')
    assert not (build and 'cover' in sys.argv)
    best={v:list(map(max,zip(*(values(f) for f in cases(v))))) for v in range(30,151,5)}
    chosen={}
    with ((root/'dense.csv') if build else path).open() as f:
        data=csv.reader(f);head=next(data)
        for row in data:
            n,q,e,h=map(int,row[:4])
            assert 700<=e<=1300 and 4000<=q<=h<=7800
            val=inf if row[5] else int(row[9])
            if val<inf:assert val-int(row[8])==1
            if replay:
                assert [str(i) if i is not None else '' for i in trace(F(n,100),F(e,10),q,7800)]==row[3:]
            for j in range(q-4000,h-3999):
                if best[n][j]<val:
                    best[n][j]=val;chosen[n,j]=tuple(row)
    lb=min(map(min,best.values()))
    assert lb==4926677988149
    if not build:
        for n,col in best.items():
            for j,val in enumerate(col):
                if val>=lb+2:continue
                assert n==90 and 7054<=j+4000<=7060 and val==lb
                assert chosen[n,j][:4]==('90','7054','704','7060')
        if (root/'winner601.csv').exists():
            with (root/'winner601.csv').open() as f:
                u=list(csv.DictReader(f))
            assert [int(x['ell1000']) for x in u]==list(range(700,1301))
            assert all(x['v100']=='90' and x['q']=='7054' and int(x['maxM'])<=1777 and float(x['peakHiApprox'])<8 for x in u)
            assert int(u[4]['mseHi_e12'])==lb
            assert max(int(x['mseHi_e12']) for x in u if x['ell1000']!='704')<lb-1
    print('min known maximum',lb,'conservative RMSE lower',sqrt((lb-1)/1e12))
    if build:
        with path.open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(head);w.writerows(sorted(set(chosen.values())))
    print('additional rows',len(set(chosen.values())))
if __name__=='__main__':audit('build' in sys.argv,'replay' in sys.argv)
