import audit_k2 as au
import hashlib,math
import fractions
from fractions import Fraction as R
from math import isqrt
def mul(A,B):
 return [[sum(u*v for u,v in zip(row,col)) for col in zip(*B)] for row in A]
def tr(A):return list(zip(*A))
def scale(A,k):
 return [[k*z for z in r] for r in A]
def sub(A,B):
 return [[p-q for p,q in zip(m,n)] for m,n in zip(A,B)]
def det(A):
 a,b,c=A[0];d,e,f=A[1];g,h,i=A[2]
 return a*e*i+b*f*g+c*d*h-c*e*g-b*d*i-a*f*h
def pd(A):
 return A[0][0]>0 and A[0][0]*A[1][1]-A[0][1]**2>0 and det(A)>0
I3=[[1,0,0],[0,1,0],[0,0,1]]
G0=[[2,1,0],[1,2,0],[0,0,R(44,2756)]]
def fracmat(j):
 s=au.A[j];r=[abs(x) for x in s]
 col=[R(sum(r)-3*w,8268) for w in r]
 return [[R(13779,13780),0,col[0]],[0,R(13779,13780),col[1]],[R(r[0]-r[2],44),R(r[1]-r[2],44),1]]
MA=[fracmat(i) for i in range(27)]
Ud=math.lcm(*[x.denominator for m in MA for row in m for x in row])
AI=[[[int(x*Ud) for x in row] for row in m] for m in MA]
def exactphi(word):
 p=I3
 for j in word:p=mul(AI[j],p)
 return p,Ud**len(word)
def qpd(p,m,un,alpha):
 return pd(sub(scale(p,(un*alpha.numerator)**2),scale(mul(mul(tr(m),p),m),alpha.denominator**2)))


def boundtest():
 K=[[2,1,0],[1,2,0],[0,0,R(829516,1000000)]]
 for i,z in enumerate(MA):
    F=mul(mul(tr(z),G0),z)
    assert pd(sub(scale(G0,R(1000003,1000000)**2),F))
    y=sub(z,I3);y[2]=[0,0,0]
    assert pd(sub(scale(G0,R(24,10000)**2),mul(mul(tr(y),G0),y)))
    for wv in MA:
        assert pd(sub(scale(G0,R(26,100)),sub(mul(mul(tr(z),K),z),mul(mul(tr(wv),K),wv))))
 print('27 x 27 Hessian check OK')
def plus(m,n):return sub(m,scale(n,-1))
def Gnorm(x,g2=False):
 a,b,c=x
 return (a*a+b*b+(a+b)**2)*2756+44*c*c
pi=[[4295597,2652120,-109684],[2652120,4304660,-159389],[-109684,-159389,28056]]
def cm(word,alpha=R(997,1000)):
 m,d=exactphi(word)
 assert qpd(pi,m,d,alpha)
 t=sub(scale(I3,d),m)
 assert pd(sub(scale(G0,R(8,100)**2*d*d),mul(mul(tr(t),G0),t)))
 print('contraction confirmed')
Q=au.Q;D=au.D;Vv=829516;NN=10**6;ZS=NN*D
def adv(x,ph,i,t):
    y=au.step(x,i,t)
    ch=[y[0]-x[0],y[1]-x[1],0]
    pp=[sum(q*r for q,r in zip(rw,ph))//Ud+d for rw,d in zip(AI[i],ch)]
    return y,pp,ch
def sd(x,t,old):
    out={}
    for j,(m,y,F) in au.options(x,old,t).items():
        r1,r2,r3=[100*z-e for z,e in zip(au.abc(y),au.E[(t+1)%2000])]
        phi=AI[j]
        g=[200*(NN*((r1-r3)*phi[0][k]+(r2-r3)*phi[1][k])+Vv*100*y[2]*phi[2][k]) for k in range(3)]
        out[j]=(F[0]*NN+F[2]*Vv,F[1]*NN+F[3]*Vv,g,m,y[2])
    return out
def grad_radius(gg):
    a,b,c=gg
    val=44*2*(a*a+b*b-a*b)+3*2756*c*c
    return math.isqrt(val//132)+1
from decimal import Decimal
def intx(x):return tuple(int(Decimal(q)*Q) for q in x)
def build():
    xc=intx(['80.86258968586776','-41.041230953415344','.37813451754617255'])
    aa=intx(['80.83018924088474','-39.43661203986516','2.877128987555458'])
    x=xc;old=18;u=[];p=aa; au.R=Q//10**8
    for t in range(1000):
        a=sd(x,t,old)
        val=min(d[0]for d in a.values())+1456*ZS//100
        j=min((d[3],d[1],i) for i,d in a.items() if d[1]<=val)[-1]
        u.append(j)
        x,p,ds=adv(x,p,j,t)
        old=j
    assert old==8 and sum(abs(q+r) for q,r in zip(x,xc))*10**10<Q and sum(abs(q+r) for q,r in zip(p,aa))*10**8<Q
    print('word',hashlib.sha256(bytes(u)).hexdigest())
    return u,xc,aa
u,xc,aa=build()
xh=['-14.465528657976','81.660707096990','7.783367064577']
seqH=[6,6,12,15,15,15,12,3,6,15,15]+u[559:]
def matvec(A,y,den=Ud):
    return [sum(b*v for b,v in zip(r,y))//den for r in A]
def forward(ph,j):return [[x//Ud for x in a] for a in mul(AI[j],ph)]
qP=scale(I3,Q)
def calc(tail=False):
    x,p,j,start,wd=(xc,aa,18,0,u) if tail else (intx(xh),[0]*3,15,548,seqH)
    V=qP
    if not tail:ch=[0]*3
    else: ch=[a-b for a,b in zip(xc,au.backwards(xc,18,1999))];ch[2]=0
    ecollect=[];sel=[];derM=[];nmax=0
    dr=[];vsum=[0]*3;dps=0;current=0;m0=[]
    for t,i in enumerate(wd,start):
        est=[c-d for c,d in zip(p,ch)]
        data=sd(x,t,j);assert i in data
        j0=min(data,key=lambda v:data[v][0])
        def row(j1,j2,sign):
           grad=[a-b for a,b in zip(data[j1][2],data[j2][2])]
           gn=(grad_radius(grad)*Q*10**9)//(Ud*ZS)+1
           g=(data[j1][0]-data[j2][1])*10**9//ZS
           y=sum(a*b for a,b in zip(grad,est))*10**9//(Ud*ZS)
           grad2=matvec(tr(V),grad,Q)
           return (g,gn,y,sign,grad2,(t,j1,j2))
        for w in data:
            if i==w:continue
            sel.append(row(w,i,1))
            if data[w][3]==data[i][3]:sel.append(row(w,i,0))
            if data[w][3]<data[i][3]:sel.append(row(w,j0,-1))
        v=data[i][3];m0.append(v)
        x,p,ch=adv(x,p,i,t)
        j=i;V=forward(V,i)
        nmax=max(nmax,Gnorm(p))
        if tail:
            assert Gnorm(p)<=105**2*2756*D//10000 and Gnorm(est)<=111**2*2756*D//10000
            assert Gnorm(ch)<36*2756*D//10000 and abs(x[2])<Q*55//10
        else:
            assert Gnorm(p)<132**2*2756*D//10000 and Gnorm(est)<132**2*2756*D//10000
            assert abs(x[2])<Q*7784//1000
        e=[q*100-r for q,r in zip(au.abc(x),au.E[(t+1)%2000])]
        c0=[e[0]-e[2],e[1]-e[2],0]
        vsum=[a+b for a,b in zip(vsum,matvec(tr(V),c0,Q))]
        dps+=sum(a*b for a,b in zip(e,au.abc(p)))
        current=sum(a*a for a in e);ecollect.append(current)
        dr.append((dps,grad_radius(vsum)))
    if not tail:
        assert sum(abs(q+r) for q,r in zip(x,xc))*10**9<Q
    print('rows',len(sel),'max der norm',(nmax/2756/Q**2)**.5,
    'cum dp',[f([a for a,v in dr])/(100*Q**2) for f in (min,max)],'cum var max',max(v for a,v in dr)/(100*Q))
    return x,p,V,sel,dr,m0,ecollect

def certify(ppm=137,tailcount=800,hs=(1200,1470,3700),show=True):
 pr=calc();ta=calc(True)
 err=[-p-q for p,q in zip(pr[1],aa)]
 assert sum(a*b*c for a,y in zip(err,pi) for b,c in zip(err,y))*10000<(13425*Q)**2*10**6
 n0=10**13
 rate=998;alpha=n0;states=[];z=err
 # slope vector e=−p_pre,end−p0, deviation from anchored anti orbit
 for n in range(tailcount+1):
    A=200000 if ppm<=139 else 210000
    ev=134250*ppm+A
    uns=(ev*alpha)//n0+2
    dr=A*alpha//n0+(n*alpha*418*13425*ppm*ppm*1000)//(998*n0*10**7)+4
    states.append((z, min(10**9,dr*1004//1000+1),uns*1004//1000+1))
    z=[-q for q in matvec(ta[2],z,Q)];alpha=(rate*alpha+999)//1000
 def test(c,isTail):
    wd=u if isTail else seqH
    thres=(330000 if isTail else 140000)
    loss0=(16000 if isTail else 110000)
    low=[0]*len(wd);high=[10**12]*len(wd);pure=[10**12]*len(wd)
    used=0;li=[]
    for g,gn,v,sg,gg,(t,i,b) in c[3]:
        h=loss0 if isTail or t!=548 else 3000000
        base=g-gn*h//10**9-thres-50
        if not isTail:
            val=base-abs(v)*ppm//10**6-1
            t-=548
        else:
            old=base-abs(v)*ppm//10**6-1
            val=old-gn*states[0][2]//10**9-1
            if min(abs(val+a*10**7*sg) if not sg else (val+a*10**7*sg) for a in hs)<200000000 or not sg and val<200000000:
                used+=1;idx=tailcount
                val=old-gn*states[-1][2]//10**9-1
                for ix,(z,dr,rr) in enumerate(states[:-1]):
                    d=sum(a*b for a,b in zip(gg,z))*10**9//(Ud*ZS)
                    cut=max(old-gn*rr//10**9,base-abs(v+d)*ppm//10**6-gn*dr//10**9)-4
                    if cut<val:val=cut;idx=ix
                if not sg:li.append((val,idx,t,i,b))
        if sg==1:low[t]=max(low[t],-val)
        if sg==-1:high[t]=min(high[t],val)
        if not sg:pure[t]=min(pure[t],val)
    allowed=[[a for a in hs if l<a*10**7<h and p>0]for l,h,p in zip(low,high,pure)]
    print('tail?',isTail,'n signs',used,'minimum',sorted(li)[:3],'exceptions',[(i,l,h,p)for i,(l,h,p,a) in enumerate(zip(low,high,pure,allowed)) if not a][:4])
    print('span',min(max(min(10**7*a-l,h-10**7*a,p) for a in hs) for l,h,p in zip(low,high,pure))/10**9)
    if isTail: print('forced',[(a,len([i for i,l in enumerate(allowed) if l==[a]]))for a in hs])
    return allowed,low,high,pure
 early=test(pr,False);later=test(ta,True)
 e=pr[-1]+ta[-1]*2;m=pr[-2]+ta[-2]*2
 print('max M',max(sum(m[i:i+2000]) for i in range(453)),'E',max(sum(e[i:i+2000])for i in range(453))/D)
 return early,later

def gen():
 e,l=certify()
 def optimal(p,ps):
    hs=(1200,1470,3700);sel={a:(0,[(0,a)]) for a in p[0]}
    for i,S in enumerate(p[1:],1):
        sel={a:min((c+int(a!=b),seq if a==b else seq+[(i,a)]) for b,(c,seq) in sel.items()) for a in S}
    print('example',min(sel.values())[0],min(sel.values())[1][:20])
 print([(k+548,l1) for k,l1 in enumerate(e[0]) if 1470 not in l1][:12])
 print([(k,l1)for k,l1 in enumerate(l[0]) if 1470 not in l1])
 optimal(e[0]+l[0]*2,None)
 for a in (e,l):
    a0=a[0];u=max(lo for lo in a[1]if lo<16*10**9)/1e9
    up=min(hi for lo,hi in zip(a[1],a[2]) if lo>12*10**9 and lo<16*10**9)/1e9
    print('mid level projection',u,up)
if __name__ == '__main__':
    boundtest()
    cm(u)
    gen()
