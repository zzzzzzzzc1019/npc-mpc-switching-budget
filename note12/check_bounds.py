"""Rank enclosure for sparse challengers. Lower bound all prices, upper bound witnesses.
Full re-execution of challenge rows with the generator enabled by 'replay'.
"""
from challenge import order,trace,F,root,sqrt,csv,sys,inf,cases
from collections import deque
def minimax(x,r):
    d=deque();best=(inf,None)
    for i,z in enumerate(x):
        while d and x[d[-1]]<=z:d.pop()
        d.append(i)
        if d[0]<i-2*r:d.popleft()
        if i>=2*r and x[d[0]]<best[0]:best=x[d[0]],i+4000-r
    return best
def check(replay=False,dense=False):
    V=list(range(30,151,5))
    low={};high={};cert={};counter=0
    for n in V:
        data=[]
        for path in cases(n):
            with path.open() as fp:
                row=list(csv.DictReader(fp))
            idx=[]
            for j,z in enumerate(row):
                assert int(z['left'])==4000+len(idx)
                value=inf if z['fail'] else int(z['mseHi_e12'])
                idx.extend([(value,j)]*(int(z['right'])-int(z['left'])+1))
            assert len(idx)==3801
            data.append(idx)
        base=[max((a,b,c) for b,z in enumerate(y) for a,c in [z]) for y in zip(*data)]
        low[n]=[v[0] for v in base]
        cert[n]=[v[1:] for v in base]
        # Width on every successful row is one integer unit.
        for path in cases(n):
            with path.open() as f:
                assert all(z['fail'] or int(z['mseHi_e12'])-int(z['mseLo_e12'])==1 for z in csv.DictReader(f))
    obs={}
    with (root/('dense.csv' if dense else 'challenges.csv')).open() as f:
        for z in csv.DictReader(f):
            n,q,e,h=(int(z[k]) for k in ('v100','q','ell1000' if dense else 'ell100','R'))
            assert e in order and 4000<=q<=h<=7800
            if replay:
                assert [str(i) if i is not None else '' for i in trace(F(n,100),e,q,7800)]==list(z.values())[3:]
            val=inf if z['fail'] else int(z['mseHi_e12'])
            if not z['fail']:assert val-int(z['mseLo_e12'])==1
            for i in range(q-4000,h-3999):
                rec=obs.setdefault((n,i),{})
                assert rec.get(e,val)==val
                rec[e]=val
                if val>low[n][i]:cert[n][i]=(e,q)
                low[n][i]=max(low[n][i],val)
            counter+=1
    for n in V:high[n]=[z if len(obs.get((n,i),{}))==len(order) else inf for i,z in enumerate(low[n])]
    table=[]
    for r in ([0,1,2] if dense else [0,1,2,5,10]):
        t,n,c=min((z,n,c) for n in V for z,c in [minimax(high[n],r)])
        lb=min(minimax(low[v],r)[0] for v in V)
        assert t==lb<inf
        # Identical boundary: despite rounding, every competitor pays either a
        # strictly larger lower band, or the very same maximizing base trajectory.
        hit={cert[n][i] for i in range(c-4000-r,c-4000+r+1) if low[n][i]==t}
        assert len(hit)==1,hit
        for v in V:
            assert all(z>=t+2 or z<=t-2 or (v==n and cert[v][i] in hit) for i,z in enumerate(low[v]))
        assert max(high[n][c-4000-r:c-4000+r+1])==t
        print('bounds',r,n,c,t-1,t,sqrt(t/1e12),hit,flush=True)
        table.append((r,n,c,t-1,t,sqrt(t/1e12)))
    print(counter,'challenges,',len(obs),'affected parameter pairs')
    with (root/('finite601.csv' if dense else 'finite61.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('radius v100 q mseLo_e12 mseHi_e12 rmse'.split());w.writerows(table)
if __name__=='__main__':check('replay' in sys.argv)
