from bfs import A, F, probe, fac, cert, rem, math
def reproduce(R,cut):
    x=(68*A,A*18//10,-698*A//10,-7994*A//1000)
    last=15;e=n=peak=mv=0;changed=[];records=[]
    lower=0;higher=500*fac;unc=8*cert
    for k in range(2000):
        c=probe(k,x,last)
        mn=min(i[1]for i in c)
        scale=(48 if k==0 else 125 if k==1 else 14)*fac
        H=scale+int(F(R)*fac) if k>=max(cut,2) else scale
        index=next(i for i,b in enumerate(c) if b[1]-mn<=H)
        m,g,s,x,cost=c[index]
        assert mn+H-g>unc
        assert all(a[1]-mn-H>unc for a in c[:index])
        assert all(v[0]!=m or v[2]==s or v[1]-g>unc for v in c)
        if k>=max(cut,2):
            lower=max(lower,g-mn-scale)
            if index>0:higher=min(higher,min(o[1]for o in c[:index])-mn-scale)
        if g-mn>scale:changed.append((k,s))
        e+=cost;n+=m;peak=max(abs(x[3]),peak);mv=max(mv,n+rem[k])
        records.append(s);last=s
    return lower,higher,math.sqrt(e/(6000*A*A)),n,mv,peak/A,changed,records
i=F(1,10**10)
# probe an interior representative near the initial left endpoint of every cell; include all transition edges
def part():
    x=F(0);up=0;out=[]
    while x<=F('.4'):
        l,u,rm,n,m,d,h,w=reproduce(x,2)
        assert l==up,(l/fac,up/fac)
        assert u-l>i*fac
        out.append((l/fac,u/fac,rm,n,m,d))
        up=u;x=F(u,fac)+i
    print('free constants',len(out),'max',*[max(b[k] for b in out)for k in (2,3,4,5)],'tail',out[-1])
part()
for r,t in [('.4',304),('.4',852),('.4',2),('.40093',2)]:
    l,u,rm,n,m,d,h,w=reproduce(F(r),t)
    print('case',r,t,l/fac,u/fac,rm,n,m,d,h[:3],w[t-1:t+2])
