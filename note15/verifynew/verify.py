"""Postprocessing. All thresholds and comparisons use integers or rationals."""
from dualcheck import *
P=10**12
def direct(v,q,e4):
    """Full directed propagation. Record hard failures rather than suppress them."""
    x,h,s=x0,h0,s0
    ms=list(snap['on'])
    a=b=F(snap['peak_prior'])
    L=U=0
    t=center(v,q)
    n,i,u=t
    for k,(e,ne,r) in enumerate(sources(),30):
        row=cells(x,h,s,e,ne,r)
        w,m,_,I,_,Z=select(row,t)
        assert all((l-I)*n+(z-Z)*i+(p-m)*u>0 for j,p,l,_,z,_ in row if j!=w),(e4,k,'undecided action')
        ms.append(m//SS)
        x,h=step(x,h,s,e,e4);s=w
        y,f=step(x,h,s,ne,e4)
        for l,h1 in [h,f]:
            a=max(a,F(max(l,-h1),S));b=max(b,F(max(-l,h1),S))
        if k>=2000:
            l0,h0v=norm(y,r);L+=l0;U+=h0v
    sums=[0]
    for m in ms:sums.append(sums[-1]+m)
    peak=max(x-y for x,y in zip(sums[2000:],sums))
    assert len(ms)==4000
    return [e4,peak,scaled(a),upper(b),scaled(F(L,6000*SS)),upper(F(U,6000*SS)),'direct']

def coarse(row):
    e,k,m,d,s,g=[int(row[key]) for key in ['e4','k','open','dAbsE13','ssE12','marginE14']]
    assert row['status']=='same' and k==4000 and g>1200000000
    assert 0<=m<=6000 and d>=0 and s>=0
    lo=max(scaled(F(snap['peak_prior'])),d//10-20000)
    hi=max(upper(F(snap['peak_prior'])),-(-d//10)+20000)
    return [e,m,lo,hi,max(0,s//6000-52000000),-(-s//6000)+52000000,'fixed']

def finish(v,q,target):
    with (target/'fast.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert [(int(t['e4']),int(t['v6']),int(t['q']),int(t['pair'])) for t in rows]==[(e,v,q,3) for e in range(7000,13001)]
    a=[]
    reasons={'margin_or_range':0,'hard_boundary':0,'max_mse':0}
    for row in rows:
        e=int(row['e4'])
        if row['status']=='check':
            w=direct(v,q,e);reasons['margin_or_range']+=1
        else:
            w=coarse(row)
            if w[2]<=8*P<w[3]:
                w=direct(v,q,e)
                reasons['hard_boundary']+=1
        a.append(w)
    bound=max(z[4] for z in a)
    for i,z in enumerate(a):
        if z[-1]=='fixed' and z[5]>=bound:
            t=direct(v,q,z[0])
            assert z[1]==t[1] and z[2]<=t[3] and z[3]>=t[2] and z[4]<=t[5] and z[5]>=t[4]
            a[i]=t
            reasons['max_mse']+=1
            bound=max(bound,t[4])
    with (target/'verified.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('e4 M Dlo12 Dhi12 MSElo12 MSEhi12 method hard'.split())
        for z in a:
            hard='fail' if z[1]>1777 or z[2]>8*P else 'pass' if z[3]<=8*P else 'unknown'
            w.writerow(z+[hard])
    m=max(z[1] for z in a)
    dl=max(z[2] for z in a);du=max(z[3] for z in a)
    maxerr=max(z[5] for z in a)
    assert maxerr-bound<=1
    failure=[z[0] for z in a if z[1]>1777 or z[2]>8*P]
    unresolved=[z[0] for z in a if z[1]<=1777 and z[2]<=8*P<z[3]]
    peak=[z[0] for z in a if z[5]>=bound]
    others=[z[5] for z in a if z[5]<bound]
    report=dict(v6=v,q=q,first_e4=7000,last_e4=13000,n=len(a),
                status='fail' if failure else 'unknown' if unresolved else 'pass',
                failed=len(failure),undecided=len(unresolved),
                first_failure_e4=min(failure,default=None),first_unknown_e4=min(unresolved,default=None),
                max_M=m,first_maxM_e4=next(z[0] for z in a if z[1]==m),
                peak_D12=[dl,du],peak_MSE12=[bound,maxerr],
                peak_MSE_possible_e4=peak,unique_worst_MSE=len(peak)==1,
                upper_other_MSE12=max(others,default=None),
                direct_rechecks=reasons)
    s=json.dumps(report,indent=2)
    print(s);(target/'summary.json').write_text(s+'\n',encoding='utf8')
