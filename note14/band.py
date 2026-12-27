"""Price interval propagation with outward rounding. NOT a sampled search.
All price values in a closed interval follow all possibly winning children.
A child can be cut only on an established failure. Fixed external v=.8.
"""
from contest import *
from collections import Counter
Z=10**26
EDGE=18000*Z
MASK=(1<<(1999*2))-1
def supported(C,tol):
    # Three-way interval test (strictly supported, uncertain, excluded).
    ans=[1]
    for m in range(1,4):
        a=max([0]+[(C[m]-C[j])*(6//(j-m)) for j in range(m+1,4)])
        b=min((C[j]-C[m])*(6//(m-j)) for j in range(m))
        ans.append(1 if b>a+12*tol else (-1 if b<a-12*tol else 0))
    return ans
def prefix(e,intervals,cap=9600,n=80,until=4000,limit=None,verbose=False,dv=0,dq=0,mode='W'):
    ell=F(e,10);unit=100*D*D
    assert 700<=e<=1300 and 0<n<=150 and until<=4000 and 0<=dv<=1000
    assert 0<=dq<=100*Z and isinstance(dq,int) and isinstance(dv,int)
    assert mode=='W' or (mode in ('P','E') and not (dq or dv))
    hist=sum(c<<(2*(29-j)) for j,c in enumerate(ON))
    assert len(ON)==30
    b=1;pre=[]
    for k,(now,ne,r,_) in enumerate(sources(),30):
        b=grow(b);u=grow(b)
        assert 10*u<D
        tol=2*600*100*5000000*u*D
        pre.append((now,ne,r,u,tol))
    assert len(pre)==3970
    st=[(lo,hi,30,X,H,A,hist,sum(ON)) for lo,hi in intervals]
    stats=Counter();depth=Counter();unknown=[];start=time.monotonic()
    while st:
        lo,hi,k,x,h,s,seq,w=st.pop()
        if k==until or (limit and stats['nodes']>=limit):
            unknown.append((lo,hi));continue
        stats['nodes']+=1;depth[k]+=1
        if verbose and not stats['nodes']%100000:
            print(e,stats['nodes'],len(st),k,lo/Z,hi/Z,len(unknown),round(time.monotonic()-start),flush=True)
        now,ne,r,u,tol=pre[k-30]
        px,ph=advance(x,h,s,now)
        x,h=plant(x,h,s,now,ell)
        C=[None]*4;Y=[None]*4;opts=[[] for _ in range(4)]
        for j,m in allow[s]:
            i,d=advance(px,ph,j,ne)
            l=i[0]-r[0];a=i[1]-r[1];c=i[2]-r[2]
            assert max(abs(l),abs(a),abs(c),abs(d))<10**5*D
            z=600*(100*(l*l+a*a+c*c)+n*d*d)
            if C[m] is None or z<C[m]:C[m]=z;Y[m]=d*d
            opts[m].append((z,j,d*d))
        base=min(C);num=0
        vmax=600*100*dv
        if mode=='P':sup=supported(C,tol)
        if mode=='E':sup=[1]*4
        if mode=='W' and k==30:
            # For any nominal center above EDGE, holding wins uniquely as well.
            assert C[0]-base-tol>cap*unit
            assert all((c-C[0]-tol-(vmax*abs(y-Y[0])+999999)//1000000)*Z+
                       (EDGE-dq)*m*unit>0 for m in range(1,4) for c,j,y in opts[m])
        for m,z in enumerate(C):
            if mode!='W' and sup[m]==-1:continue
            for c,j,d2 in opts[m]:
                if c>z+tol+(vmax*abs(d2-Y[m])+999999)//1000000:continue
                L=lo;U=hi
                if mode=='W':
                    for r,y in enumerate(C):
                        slack=tol+(vmax*abs(d2-Y[r])+999999)//1000000
                        if m<r:
                            L=max(L,(c-y-slack)*Z//((r-m)*unit)-dq)
                        elif m>r:
                            U=min(U,-((c-y-slack)*Z//((m-r)*unit))+dq)
                else:
                    L=max(L,(c-base-tol)*Z//unit)
                    for r in range(m):
                        if sup[r]>0:U=min(U,-((base-C[r]-tol)*Z//unit))
                if L>U:continue
                num+=1
                if w+m>1777:stats['M']+=1;continue
                if c-base-tol>cap*unit:stats['g']+=1;continue
                _,d=plant(x,h,j,ne,ell)
                if abs(d)-10*u>8*D:stats['D']+=1;continue
                st.append((L,U,k+1,x,h,j,((seq<<2)+m)&MASK,w+m-(seq>>(2*1998))))
        assert num
    out=[]
    for a,b in sorted(unknown):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(out[-1][1],b))
        else:out.append((a,b))
    print('site',e,dict(stats),'surviving',len(unknown),'intervals',len(out),'width',sum(b-a for a,b in out)/Z,
          'depth',max(depth,default=-1),'peak width',max(depth.values(),default=0),flush=True)
    return out
if __name__=='__main__':
    site=int(sys.argv[1]) if len(sys.argv)>1 else 1292
    allq=[(0,EDGE)]
    dv=int(sys.argv[3]) if len(sys.argv)>3 else 0
    dq=int(sys.argv[4])*Z//1000 if len(sys.argv)>4 else 0
    mode=sys.argv[5] if len(sys.argv)>5 else 'W'
    if mode=='W':
        tail=prefix(site,allq,until=31,dv=dv,dq=dq)
        assert not tail or tail[-1][1]<EDGE
    else:allq=[(0,9600*Z)]
    r=prefix(site,allq,until=int(sys.argv[2]) if len(sys.argv)>2 else 4000,limit=3000000,verbose=True,dv=dv,dq=dq,mode=mode)
    print('first',[(l/Z,h/Z) for l,h in r[:8]])
    if r:raise SystemExit('Not excluded: at least one unresolved price interval')
    print('EXCLUDED',mode,site,dv,F(dq,Z))
