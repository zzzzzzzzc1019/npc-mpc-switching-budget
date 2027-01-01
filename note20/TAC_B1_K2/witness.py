from bfs import A, F, probe, fac, cert, rem, math
def reproduce(R):
    x=(68*A,A*18//10,-698*A//10,-7994*A//1000)
    last=15;e=n=peak=mv=0;changed=[];records=[]
    lower=0;higher=500*fac;unc=8*cert
    trace=[]
    for k in range(2000):
        c=probe(k,x,last)
        mn=min(i[1]for i in c)
        scale=(48 if k==0 else 125 if k==1 else 14)*fac
        H=scale+int(F(R)*fac) if k in Kset else scale
        index=next(i for i,b in enumerate(c) if b[1]-mn<=H)
        m,g,s,x,cost=c[index]
        assert mn+H-g>unc
        assert all(a[1]-mn-H>unc for a in c[:index])
        assert all(v[0]!=m or v[2]==s or v[1]-g>unc for v in c)
        if k in Kset:
            lower=max(lower,g-mn-scale)
            if index>0:higher=min(higher,min(o[1]for o in c[:index])-mn-scale)
        if g-mn>scale:changed.append((k,s))
        e+=cost;n+=m;peak=max(abs(x[3]),peak);mv=max(mv,n+rem[k])
        trace.append((k,last,s,m,(g-mn)/fac,cost/(A*A),[r/A for r in x]));last=s
    return lower,higher,math.sqrt(e/(6000*A*A)),n,mv,peak/A,changed,trace

Kset=[213,580,647,852,998,1076,1090,1440,1519,1556,1734,1783]


for lo,hi in [('.14','.15'),('.146046901','.146046902')]:
    p,q=[reproduce(r) for r in (lo,hi)]
    for r,w in zip((lo,hi),(p,q)):
        print(r, 'R Mnew Mall D', w[2:6], 'departures',w[6])
    delta=[k for k in range(2000) if p[-1][k][2]!=q[-1][k][2]]
    assert delta==[1440,1441] and p[2]<1.44<q[2] and p[3:5]==q[3:5]==(1740,1777)
    print('changes',[(k,p[-1][k][2],q[-1][k][2])for k in delta])
