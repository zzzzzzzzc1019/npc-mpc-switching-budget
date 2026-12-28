"""Exact ties, boundary provenance and feasible/infeasible/feasible demonstrations."""
from exact_row import *
def trace(v,q,p,n,side=0):
    x=c.start(0); s=22; best=F(0); kmax=None; acts=[];ties=[]; fail=None;path=[]
    for k in range(n):
        t=c.predict(x,s,k)
        value={j:(600*i+q*m)*v.denominator+600*z*v.numerator for j,(i,z,m) in t.items()}
        a=min(t,key=lambda j:(value[j],side*t[j][1],j))
        equal=[j for j in t if value[j]==value[a]]
        if len(equal)>1:ties.append([k,s,a,[[j,c.moves[s][j]] for j in sorted(equal)]])
        z=c.run_step(x,s,k,p)
        _,dd,den=c.run_step(z,a,k+1,p)
        d0=F(dd,den); acts.append(a);path.append(float(d0))
        if abs(d0)>best:best,kmax=abs(d0),k+2
        if abs(d0)>8 and fail is None:fail=[k+2,float(d0)]
        x,s=z,a
    return dict(ell=p/10,peak=float(best),peak_state=kmax,first_excess=fail,actions=acts,delta_V=path,ties=ties)
def status(o):
    return all(z['first_excess'] is None for z in o)
if __name__=='__main__':
    M=json.load(open(d/'row_8531_96_100.json'))
    results=[]
    for h in [12,14,23,25,35]:
        part=M['updated'][str(h)]['all'][0]
        v=F(part['lo_frac'])
        r={}
        for side in (-1,0,1):
            r[side]=[trace(v,8531,p,h,side) for p in (7,10,13)]
        assert not status(r[-1]) and status(r[1]) and status(r[0])==part['closed_lo']
        changes=[]
        for left,mid,right in zip(r[-1],r[0],r[1]):
            if left['first_excess']:
                pos=next(k for k,(a,b) in enumerate(zip(left['actions'],right['actions'])) if a!=b)
                changes.append(dict(ell=left['ell'],split=pos,actions=[x['actions'][pos] for x in (left,mid,right)],
                     ties=[row for row in mid['ties'] if row[0]==pos],fail=left['first_excess'],rightPeak=right['peak']))
        print(h,part['lo'],part['closed_lo'],changes)
        results.append(dict(h=h,v=part['lo'],closed=part['closed_lo'],changes=changes))
    samples={}
    for q,values in [(8531,[563852,563853]),(7423,[540000,550000,570000]),(6780,[390000,392000,395000]),(7054,[490000,500000,550000])]:
        for p in values:
            records=[trace(F(p,10**6),q,t,96) for t in (7,10,13)]
            test=status(records)
            assert test==(p not in [563852,550000 if q==7423 else -1,392000,500000])
            samples[f'{p}_{q}']=dict(D=max(z['peak'] for z in records),pass96=test,records=records)
            print(p,q,max(z['peak'] for z in records),test)
    (d/'witnesses.json').write_text(json.dumps(dict(boundaries=results,samples=samples),indent=1))
