"""Trace the simultaneous active comparisons at a discontinuity."""
from row_check import *
def trace(v,q,n,p,side):
    X,s=Y,22;ties=[];moves=[];first_fail=None
    for k in range(n):
        tab=scores(X,s,k)
        rank=sorted((((i*q.denominator+m*q.numerator)*v.denominator+z*q.denominator*v.numerator,side*z,j) for j,(i,z,m) in tab.items()))
        a=rank[0][2];moves.append(a)
        if rank[0][0]==rank[1][0]:
            assert len(rank)==2 or rank[2][0]>rank[0][0]
            b=rank[1][2]
            u,z,m=(x-y for x,y in zip(tab[a],tab[b]))
            if z==0:raise ValueError('horizontal tie')
            aa=F(-u,z);bb=F(-m,z);assert aa+bb*q==v
            ties.append(dict(k=k,last=s,choices=[a,b],line=[str(aa),str(bb)]))
        X=next_x(X,S[s],k,p)
        _,d,t=next_x(X,S[a],k+1,p)
        if abs(d)>8*t:
            first_fail=[k+2,float(F(d,t))];break
        s=a
    return dict(ties=ties,failure=first_fail)
def run(file,checks):
    data=json.loads((here/file).read_text())
    ev=next(e for e in data['events'] if e['kind']=='jump')
    q=F(ev['q']);v=F(ev['right'][0])+q*F(ev['right'][1]);assert float(v)==ev['approx'][2]
    h=data['h']
    out=dict(h=h,at_q=float(q),v=float(v),cases={})
    for p in checks:
        events={side:trace(v,q,h,p,side) for side in (-1,0,1)}
        out['cases'][p]=events
        for k,t in events.items():
            print(h,p,k,[(z['k'],z['last'],z['choices'],float(F(z['line'][1])*10**6)) for z in t['ties']],t['failure'])
    a,b=[out['cases'][p][0]['ties'][0]['line'] for p in checks]
    assert q==(F(a[0])-F(b[0]))/(F(b[1])-F(a[1]))
    other=next(iter({7,10,13}-set(checks)))
    check_other=trace(v,q,h,other,0)
    assert not check_other['ties'] and not check_other['failure']
    out['cases'][other]={0:check_other}
    return out
if __name__=='__main__':
    out=[run('lower_6500_7700_26.json',(7,13)),run('lower_6800_7100_96.json',(7,10))]
    (here/'cause.json').write_text(json.dumps(out,indent=1))
