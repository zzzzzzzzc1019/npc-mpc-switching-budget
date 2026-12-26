"""Snapshot experiment only. plant ell in percent, predictor always nominal.
Separate verification by one representative point per terminal interval.
No private inputs or NumPy required. Run after or during sweep12.py.
"""
from sweep12 import root,archive,dataset,F,D
from orbit import X,H,A,ON,P,V,states,allow,advance,sources
import sys,time,csv
from math import inf
def plant(x,h,a,e,ell):
    p=[V*j+h*abs(j) for j in states[a]]
    z=sum(p)
    r=tuple(i+((30*y-3*i-5*(3*b-z))*100)//(41340*ell) for i,y,b in zip(x,e,p))
    return r,h-sum(i for i,j in zip(x,states[a]) if not j)//44
def grow(b):return (1014*b+999)//1000+10**6
def trace(v,ell,lo,cap):
    assert 70<=ell<=130 and 0<v<=F(3,2)
    a,den=v.numerator,v.denominator
    unit=den*D**2//100
    x,h,s=X,H,A
    hist=ON.copy()
    b=1;peak=max(abs(plant(x,h,s,sources()[0][0],ell)[1])+10*grow(1),int(P*D)+1)
    assert peak<=8*D
    right=cap;mwin=sum(hist);M=0;ss=er=0
    rightAt=None
    for k,(e,ne,r,_) in enumerate(sources(),30):
        px,ph=advance(x,h,s,e)
        x,h=plant(x,h,s,e,ell)
        b=grow(b);u=grow(b)
        assert 10*u<D
        scored=[]
        for j,m in allow[s]:
            i,d=advance(px,ph,j,ne)
            z=[t-y for t,y in zip(i,r)]
            assert max(abs(z[0]),abs(z[1]),abs(z[2]),abs(d))<10**5*D
            c=6*(den*(z[0]**2+z[1]**2+z[2]**2)+a*d*d)+m*unit*lo
            scored.append((c,j,m))
        val,s,m=min(scored)
        tol=12*den*5000000*u*D
        for c,j,n in scored:
            if s==j:continue
            diff=c-val
            assert diff>tol
            if m>n:
                step=(m-n)*unit; cut=lo+(diff-tol-1)//step
                if cut<right:
                    assert (cut+1-lo)*step>diff+tol
                    right=cut;rightAt=k
        mwin+=m-(hist[k-2000] if k>=2000 else 0)
        M=max(M,mwin);hist.append(m)
        ii,d=plant(x,h,s,ne,ell)
        peak=max(peak,abs(d)+10*u)
        assert peak<=8*D or abs(d)-10*u>8*D
        fail=('M' if M>1777 else '')+('V' if peak>8*D else '')
        if fail:return right,k,fail,M,-(-(peak*10**9)//D),'','',rightAt
        if k>=2000:
            assert max(abs(t-y) for t,y in zip(ii,r))<10**5*D
            ss+=sum((t-y)**2 for t,y in zip(ii,r));er+=5000000*u*D
    un=6000*D**2//10**12
    return right,k,'',M,-(-(peak*10**9)//D),(ss-er)//un,-(-(ss+er)//un),rightAt
def batch(n,ell,lo=4000,cap=7800):
    f=root/f'p{ell}_{n}_{lo}_{cap}.csv'
    if f.exists():return
    out=[];v=F(n,100);split=29
    print('begin',time.ctime(),n,ell,lo,cap,flush=True)
    while lo<=cap:
        r,k,fail,m,peak,a,b,at=trace(v,ell,lo,cap)
        out.append([lo,r,k,fail,m,peak,a,b,split])
        split=at;lo=r+1
        if len(out)%200==0:print(n,ell,len(out),lo,flush=True)
    with f.with_suffix('.part').open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow('left right k fail M_sofar peakHi_nV mseLo_e12 mseHi_e12 split'.split())
        w.writerows(out)
    if ell==100:
        assert f.with_suffix('.part').read_bytes()==(root/('v'+f.name.split('_',1)[1])).read_bytes()
    f.with_suffix('.part').rename(f)
    print('done',n,ell,len(out),sum(y[1]-y[0]+1 for y in out if not y[3]),time.ctime(),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:batch(*map(int,sys.argv[1:]))
    else:
        for n in (80,40,150):
            for ell in (70,130,100):batch(n,ell)
        for n in (75,85,70,90,35,45,30,50,55,60,65,95,100,105,110,115,120,125,130,135,140,145):
            for ell in (70,130):batch(n,ell)
