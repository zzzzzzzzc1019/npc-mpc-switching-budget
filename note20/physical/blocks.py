"""Integer lower bounds for the three-wire NPC model. See ../physical.md.
L=10000*ell, price=10**6*nu. run() returns the doubled, scaled block sum.
The floating single-scale lower() printout is diagnostic only.
"""
if not __debug__: raise RuntimeError('Enable assertions')
import math,numpy as np,time
from itertools import product
from fractions import Fraction as F
A=10**33
def arc(m):
    p=sum((F((-1)**i,(2*i+1)*m**(2*i+1)) for i in range(33)),F())
    return p - F(1,67*m**67),p
x,y=arc(5);u,v=arc(239)
pii=3141592653589793238462643383279502
assert F(pii,A)<16*x-4*v<16*y-4*u<F(pii+1,A)
mag=math.isqrt(200000000*A*A//3)
def cosine(j):
    j=min(j%6000,(-j)%6000)
    if j>1500:return -cosine(3000-j)
    z=j*pii//3000
    c=A
    for i in range(21,0,-1):c=A-c*z*z//((2*i-1)*2*i*A*A)
    return mag*c//A
assert F(1571,1000)**44/F(math.factorial(44))<1/A
# max angle error 1.5/A, rounded nested terms <= cosh(1.571)/A < 3/A, Taylor <1/A
Zg=[tuple(cosine(3*t+j)for j in (0,-2000,2000)) for t in range(2000)]
assert all(tuple(-q for q in Zg[t])==Zg[t+1000] for t in range(1000))
def nt(t,H,L,rel,D):
    # L=integer with 10000*ell
    g=[Zg[(t+j)%2000] for j in range(H)]
    S=[[0,0,0]]
    for u in g[:-1]:S.append([a+b for a,b in zip(S[-1],u)])
    f=[[999000*z-1378*L*(w-v) for z,w,v in zip(h,i,g[0])]for i,h in zip(g,S)]
    sf=[sum(i)for i in zip(*f)]
    return np.array([[[((H*(f[j][a]-f[j][b])-(sf[a]-sf[b])+k*9000000000*A)*D+H*4500000000*A)//(H*9000000000*A)for k in range(H)]for a,b in rel]for j in range(H)],dtype=np.int64)
def st(t,H,L,D=10**7):
    r=nt(t,H,L,[(0,1),(1,2),(2,0)],D)
    y=(r+D//2)%D-D//2
    z=(y*y).sum(axis=0).min(axis=-1)
    return sum(map(int,z))
def tri(t,H,L,D=10**6):
    r=nt(t,H,L,[(0,2),(1,2)],D)
    y=(r+D//2)%D-D//2
    a=y[:,0,:,None];b=y[:,1,None,:]
    mn=np.full((H,H,H),10**16,dtype='int64')
    for x,y in product((-D,0,D),repeat=2):
        m=(a+x)**2+(b+y)**2-(a+x)*(b+y)
        np.minimum(m,mn,out=mn)
    return int(mn.sum(axis=0).min())
def lower(q,H,ell,pen=0.):
    k=.5/math.sin(math.pi/(2*H))
    zeta=8*math.sqrt(2/3)/2756*math.sqrt((H*H-1)/12)
    return (math.sqrt((9000/1378)**2*2/3*max(0,q-1777*pen)/2000)-1e-5-zeta)/((ell+k/13780)*math.sqrt(3))

# order cyclically rotated between phases; keep all redundant states
act=np.array(list(product([1,0,-1],repeat=3)),dtype=np.int64)
vel=act[:,0:2]-act[:,2,None]
D0=10**6
def rdp(z,price,ub,reverse=True):
    H,h,q=z.shape
    if reverse:z=-z[::-1]
    G=10**12
    charge=price*10**6
    nil=10**16
    assert ub<100*G
    M=(z+D0//2)//D0
    R=z-D0*M
    def cost(a,b):return (a*a+b*b+(a-b)**2)//2
    k1=R[...,0];k2=R[...,1]
    low=cost(k1,k2)
    for i,j in ((1,0),(0,1),(1,1),(-1,-1),(0,-1),(-1,0)):
        np.minimum(low,cost(k1+i*D0,k2+j*D0),out=low)
    rem=np.cumsum(low[::-1],axis=0)[::-1]-low
    radius=1+math.isqrt(4*ub//(3*G))+1
    size=2*radius+1
    sample=np.arange(-radius,radius+1,dtype=np.int64)
    x=np.tile(sample,size);y=np.repeat(sample,size)
    z0=cost(R[0,:,0,None]-x*D0,R[0,:,1,None]-y*D0)
    r,c=np.where(z0+rem[0,:,None]<ub)
    val=z0[r,c,None]
    a=x[c]+M[0,r,0];b=y[c]+M[0,r,1]
    for j in range(1,H):
        if not len(r):return ub
        if j>1:
            # compute legal predecessor min separately by leg
            for d in (9,3,1):
                x=val.reshape(-1,3,d)
                x0=x[:,0];x1=x[:,1];x2=x[:,2]
                middle=np.minimum(x0,x2)+charge
                adjacent=x1+charge
                val=np.stack([np.minimum(x0,adjacent),np.minimum(x1,middle),np.minimum(x2,adjacent)],axis=1).reshape(-1,27)
        dx=(D0*a-z[j,r,0])[:,None]+vel[None,:,0]*D0
        dy=(D0*b-z[j,r,1])[:,None]+vel[None,:,1]*D0
        val=val+cost(dx,dy)
        if j==H-1:return min(ub,int(val.min()))
        ii,kk=np.where(val+rem[j,r,None]<ub)
        if not len(ii):return ub
        r=r[ii];a=a[ii]+vel[kk,0];b=b[ii]+vel[kk,1]
        xf=a-M[j,r,0]+radius;yf=b-M[j,r,1]+radius
        assert min(xf.min(),yf.min())>=0 and max(xf.max(),yf.max())<size
        ids=r*size**2+xf*size+yf
        support=np.zeros(h*size*size,dtype=np.int32)
        support[ids]=1
        allids=np.flatnonzero(support)
        support[allids]=np.arange(len(allids))
        vals=val[ii,kk]
        val=np.full((len(allids),27),nil,dtype=np.int64)
        np.minimum.at(val,(support[ids],kk),vals)
        r=allids//(size**2);a=M[j,r,0]+(allids//size)%size-radius;b=M[j,r,1]+allids%size-radius
    raise RuntimeError()
def block(t,H,L,price,batch=400,perblock=.16):
    r=nt(t,H,L,[(1,0),(2,0)],10**6)
    u=np.repeat(np.arange(H),H)
    v=np.tile(np.arange(H),H)
    Z=np.stack([r[:,0,u],r[:,1,v]],axis=2)
    o=(Z+D0//2)%D0-D0//2
    rk=np.argsort((o[:,:,0]**2+o[:,:,1]**2-o[:,:,0]*o[:,:,1]).sum(axis=0))
    ub=initial=math.ceil(10**12*H*(perblock+.8885*(price/10**6)))
    for j in range(0,H*H,batch):
        ub=rdp(Z[:,rk[j:j+batch]],price,ub)
    return ub,int(ub==initial)
def run(L,H,p,ratio=0,phase=1):
    assert 1000%H==0
    start=time.perf_counter()
    a=[];n=0
    for t in range(phase,1000+phase,H):
        tic=time.perf_counter()
        x,y=block(t,H,L,p,300,.188)
        a.append(x);n+=y
        if ratio: time.sleep(ratio*(time.perf_counter()-tic))
    total=2*sum(a)
    print('out',L,H,p,phase,total,n,lower(total/1e12,H,L/10000,p/1e6),round(time.perf_counter()-start,2),a[:2],flush=True)
    return total

def centerVec(t,H,L,rel,D):
    assert D%H==0
    g=[Zg[(t+j)%2000]for j in range(H)];S=[[0,0,0]]
    for q in g[:-1]:S.append([a+b for a,b in zip(S[-1],q)])
    f=[[999000*z-1378*L*(w-v)for z,w,v in zip(h,i,g[0])]for i,h in zip(g,S)]
    sf=[sum(i)for i in zip(*f)]
    return np.array([[((H*(v[a]-v[b])-(sf[a]-sf[b]))*D+H*4500000000*A)//(H*9000000000*A)for a,b in rel]for v in f],dtype=np.int64)
def fast(H,L,D=10**6):
    tic=time.perf_counter()
    pots=np.array([centerVec(t,H,L,[(0,2),(1,2)],D)for t in range(1000)])
    g=(pots[...,None]+((D//H)*np.arange(H))+D//2)%D-D//2
    del pots
    z=[]
    for i in range(0,1000,8):
        x=g[i:i+8,:,0,:,None];y=g[i:i+8,:,1,None,:]
        mx=np.maximum(abs(2*x-y),abs(2*y-x))
        mn=(x*x+y*y-x*y-D*np.maximum(mx-D,0))
        assert mn.min()>=0
        z.extend(mn.sum(axis=1).min(axis=(1,2)).tolist())
    t=np.array(z).reshape(-1,H).sum(axis=0)*2
    print('all',H,L,t[1],min(t),max(t),np.argmin(t),lower(min(t)/D**2,H,L/10000),round(time.perf_counter()-tic,2),flush=True)
    return t
