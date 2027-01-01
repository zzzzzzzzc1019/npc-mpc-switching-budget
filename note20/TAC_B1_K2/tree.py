import audit_k2 as au
from audit_k2 import Q,R,E,options,D,past,x0
import time,math,hashlib
from fractions import Fraction as Fr
K=10**6
DD=D*K; v=829516
def kids(x,j,k,rho):
    r=options(x,j,160+k)
    f={a:(K*h[0]+v*h[2],K*h[1]+v*h[3]) for a,(m,y,h) in r.items()}
    low=min(l for l,u in f.values());hi=min(u for l,u in f.values())
    base=(48 if k==0 else 125 if k==1 else 14)*DD
    top=base+(rho if k>=2 else 0)
    ks=[]
    for i,(m,y,h) in r.items():
        inf,sup=f[i]
        g0=inf-hi;g1=sup-low
        if g0>top:continue
        if any(r[b][0]==m and b!=i and f[b][1]<inf for b in r):continue
        if any(r[b][0]<m and f[b][1]<=max(low+base,inf) for b in r):continue
        # any unresolved group, endpoints => abort (no false inclusion or omission)
        assert g1<=top,('endpoint',k,i,(g0-base)/DD,(g1-base)/DD)
        assert all(f[b][0]>sup for b in r if b!=i and r[b][0]==m),('same_m',k,i)
        assert all(f[b][0]>max(sup,hi+base) for b in r if r[b][0]<m),('lower_m',k,i)
        assert (g0>base or g1<=base),('base',k,i)
        ks.append((max(0,g0-base),max(0,g1-base),i,m,y,h[0],h[1]))
    assert ks and sum(a[1]==0 for a in ks)==1,(k,r)
    return sorted(ks)
def experiment(rho='0.01',H=2000,cap=120000,rest=.32):
    assert H==2000
    rho=int(Fr(rho)*DD)
    # each root-to-leaf path: check **all** 2000 budgets against inherited history, and one whole current window
    old=[0]
    for i in past:old.append(old[-1]+i)
    # k,i,j,sseL,sseU,Q1 prefix count,Mmax, peak,rhoL,rhoH, positive jumps
    todo=[(0,x0,15,0,0,0,0,0,0,0,())]
    tick=time.perf_counter();t0=tick;N=0;leaves=[];nsplit=0
    while todo:
        k,x,j,A,B,count,mb,pk,rl,ru,w=todo.pop()
        N+=1
        if N>cap:print('capped',N,k,len(todo));break
        if N%250000==0:print('visited',N,'complete',len(leaves),'sec',round(time.perf_counter()-t0),flush=True)
        if rest and N%1200==0:
            time.sleep(rest*(time.perf_counter()-tick))
            tick=time.perf_counter()
        rows=kids(x,j,k,rho)
        if len(rows)>1:nsplit+=1
        for g0,g1,i,m,y,c,e in rows[::-1]:
            new=w if g1==0 else w+((k,i),)
            nn=count+m
            mm=max(mb,nn+old[-1]-old[k])
            d=max(pk,abs(y[2]))
            if k+1==H:
                leaves.append((max(rl,g0),max(ru,g1),A+c,B+e,mm,nn,d,new))
                continue
            todo.append((k+1,y,i,A+c,B+e,nn,mm,d,max(rl,g0),max(ru,g1),new))
    if N>cap:raise RuntimeError("incomplete search")
    assert nsplit==len(leaves)-1
    leaves.sort()
    def clean(a):
        g,h,l,u,m,n,p,w=a
        return [g/DD,h/DD,math.sqrt(l/(6000*D)),math.sqrt(u/(6000*D)),m,n,(p+R)/Q,w[:5]]
    def ok(a):return a[4]<=1777 and a[6]+R<=8*Q and a[3]*625<=1296*6000*D
    assert leaves[0][1]==0 and ok(leaves[0])
    print('radius',rho/DD,'nodes',N,'splits',nsplit,'leaves',len(leaves),'pass',sum(map(ok,leaves)),'time',round(time.perf_counter()-t0,2))
    for a in leaves[:min(4,len(leaves))]:print('first',clean(a))
    for i in (3,4,5,6):print('max',i,clean(max(leaves,key=lambda a:a[i])))
    for lab,check in [('M',lambda a:a[4]>1777),('D',lambda a:a[6]-R>8*Q),('R',lambda a:a[2]*625>1296*6000*D),('any',lambda a:not ok(a))]:
        fails=[q for q in leaves if check(q)]
        if fails: print('fail',lab,len(fails),clean(fails[0]))
    return leaves


if __name__=='__main__':
    ls=experiment('.1461',cap=8000000,rest=0)
    if ls:
        assert len(ls)==28469
        def safe(a):
            return a[4]<=1777 and (a[6]+R)<=8*Q and a[3]*625<=1296*6000*D
        def unsafe(a):return a[4]>1777 or a[6]-R>8*Q or a[2]*625>1296*6000*D
        assert all(safe(a) or unsafe(a) for a in ls)
        bad=[i for i in ls if unsafe(i)]
        assert len(bad)==1 and Fr('.1460469015478')*DD < bad[0][0] <= bad[0][1] < Fr('.1460469015480')*DD
        print('critical',len(bad),min(x[0] for x in bad)/DD,min(x[1]for x in bad)/DD, min(bad)[7])
        for frac in ('.01','.04','.08','.10','.11','.12','.13','.14','.145','.146','.14604','.14604690','.1460469015478','.1460469015480','.1461'):
            aa=Fr(frac)*DD
            sel=[a for a in ls if a[0]<=aa]
            assert max(a[1] for a in sel)<=aa
            print('envelope',frac,len(sel),sum(not safe(a)for a in sel),math.sqrt(min(a[2]for a in sel)/(6000*D)),math.sqrt(max(a[3]for a in sel)/(6000*D)),max(a[4] for a in sel),max(a[5]for a in sel),(max(a[6]for a in sel)+R)/Q)
        print('top threshold cluster',sum(a[1]<min(x[0] for x in bad)for a in ls),sum(a[0]>min(x[1]for x in bad)for a in ls))
