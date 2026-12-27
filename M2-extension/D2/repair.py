"""Larger switching weight, same plant model, three fixed inductances.
The 1.2920 pair is the archived S23/C07 control, not a new run.
"""
from replay import F,windows,first,choose,read,step,load
from collections import defaultdict
def results():
    runs,_,cmds,turns,_=load()
    assert all(int(z['initial'])==13 for z in read('actions.csv.gz') if int(z['id']) in (16,17,36,37))
    groups=defaultdict(list)
    for z in read('repair.csv.gz'):groups[z['ell']].append(z)
    assert sorted(groups)==['1.2915','1.2920','1.2925']
    for e,h in sorted(groups.items()):
        assert [int(z['k']) for z in h]==list(range(4000))
        x,y,observed0,observed1=([int(z[t]) for z in h] for t in ('old','new','base','target'))
        table=[(tuple(F(float.fromhex(z[f'f{i}']))*6_000_000 for i in range(4)),tuple(int(z[f'a{i}']) for i in range(4))) for z in h]
        assert choose(table,6811)==(observed0,x)
        proposed,frozen=choose(table,6822)
        assert all(c<=b for b,c in zip(x,frozen))
        assert all(step(a,b)==v for seq,m in [(observed0,x),(observed1,y)] for a,b,v in zip([13]+seq,seq,m))
        if e!='1.2920':
            j=16 if e=='1.2915' else 36
            for i,seq,m,q in [(j,observed0,x,6811),(j+1,observed1,y,6822)]:
                assert float(runs[i]['ell'])==float(e) and int(runs[i]['code'])==q and float(runs[i]['lambda_v'])==.8
                assert cmds[i]==seq and turns[i]==m
        k=first(observed0,observed1)
        assert first(proposed,observed0)==k and (k==-1 or proposed[k]==observed1[k])
        a,b,c=map(windows,(x,frozen,y))
        pivot=c.index(max(c))
        slack=[max(a)-u for u in a]
        direct=[u-v for u,v in zip(a,b)]
        feedback=[u-v for u,v in zip(c,b)]
        changes=[f-d-s for f,d,s in zip(feedback,direct,slack)]
        assert min(direct)>=0 and max(changes)==changes[pivot]==max(c)-max(a)
        print(e,'M_old/frozen/new',max(a),max(b),max(c),'k',k,
              'different commands',sum(u!=v for u,v in zip(observed0,observed1)),
              'worst new window starts',pivot,'feedback - direct - slack',
              feedback[pivot],direct[pivot],slack[pivot],'=',changes[pivot])
if __name__=='__main__':results()
