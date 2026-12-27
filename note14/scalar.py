"""One remaining turn-on, voltage ceiling 8 V, no added common mode constraint.
Genuine feedback. Nominal predictor and a constant, possibly mismatched plant.
Check the finite path optimum over boxes of initial state and inductance.
"""
from four import V,S,F,math,A,opts,add,diff,mag,scale,times,total,Q,rotate,step
s=A.index((0,0,-1));a=A.index((1,0,-1));b=A.index((1,1,-1))
def sqrt3inv():
    z=math.isqrt(S*S//3)
    return z,z+1
def back(e):
    # The inverse of a positive-sequence step on balanced inputs.
    from verify import cosine,sine3
    return [diff(times(x,cosine),times(diff(e[j-1],e[(j+1)%3]),sine3)) for j,x in enumerate(e)]
def begin(d):
    # d is the imbalance after the already latched step.
    inv=sqrt3inv()
    e=[scale(add(Q(1),inv),5000),scale(diff(inv,Q(1)),5000),scale(inv,-10000)]
    e0=back(e)
    r=[scale(g,1,100) for g in rotate(e)]
    c=scale(diff(V,d),1,6)
    i=[scale(diff(add(v,scale(add(V,d),j,25*2756)),scale(diff(g,scale(c,z)),1,1378)),13780,13779)
       for v,j,g,z in zip(r,(12,4,-16),e,(1,1,-2))]
    i3=scale(diff(diff(scale(i[2],1378),e0[2]),scale(diff(V,d),1,3)),660,13779*66+5)
    d0=diff(d,scale(i3,1,44))
    c0=scale(diff(V,d0),1,6)
    i0=[scale(add(diff(scale(x,1378),g),scale(c0,z)),10,13779) for x,g,z in zip(i,e0,(1,1,-2))]
    assert mag(d0)<8*S
    y,u=step(i0,d0,s,e0,V)
    assert all(q[0]<=p[1] and p[0]<=q[1] for p,q in zip(y+[u],i+[d]))
    return i0,d0,s,e0,e,r
def row(T):
    i,d,old,g,e,r=T
    ix,dx=step(i,d,old,g,V)
    result={}
    for j,m in opts[old]:
        y,u=step(ix,dx,j,e,V)
        X=total(times(diff(x,v),diff(x,v)) for x,v in zip(y,r))
        result[j]=(X,times(u,u),m)
    return result
def move(T,j,gain):
    i,d,old,g,e,r=T
    ix,dx=step(i,d,old,g,V,gain)
    y,u=step(ix,dx,j,e,V,gain)
    se=total(times(diff(x,v),diff(x,v)) for x,v in zip(y,r))
    assert mag(dx)<=8*S
    return (ix,dx,j,e,rotate(e),rotate(r)),se,u
def costs(T,n):
    return {j:(add(X,scale(Y,n,100)),m) for j,(X,Y,m) in row(T).items()}
def ew(T,t,n,price=None,tol=None):
    C=costs(T,n)
    f,m=C[t]
    if price is not None:
        assert tol is None
        for j,(v,r) in C.items():
            if j!=t:assert diff(v,f)[0]+Q(F((r-m)*price,600))[0]>0,('W',t,n,price,j)
    else:
        l,u=tol
        assert all(v[0]>f[1] for j,(v,r) in C.items() if j!=t and r==m)
        low=min(v[0] for v,r in C.values());high=min(v[1] for v,r in C.values())
        assert f[1]-low<=Q(F(l,100))[0],('E low',t,n,(f[1]-low)/S)
        assert all(v[0]-high>Q(F(u,100))[1] for j,(v,r) in C.items() if r<m),('E high',t,n)
def check(d,gain,extended=True):
    t0=begin(d)
    table=row(t0)
    # 0.51 of the old action and 0.49 of a two-turn-on action.
    sep=[diff(table[a][j],scale(add(scale(table[s][j],51),scale(table[b][j],49)),1,100))[0]
         for j in range(2)]
    assert min(sep)>0,('separation',sep)
    # A deliberately strong control: if W first drops every action exceeding
    # the remaining budget, even an old-range q=4000 can choose a.
    C=costs(t0,40)
    assert C[a][1]==1
    z=diff(C[s][0],C[a][0])
    assert z[0]>8*S and z[1]<19*S
    for j,(z,m) in C.items():
        if m<=1 and j!=a:
            assert diff(z,C[a][0])[0]+Q(F((m-1)*4000,600))[0]>0
    live=[((),t0,1,Q(0))]
    values=[]
    for k in range(4 if extended else 3):
        tmp=[]
        for path,T,budget,se in live:
            for j,m in opts[T[2]]:
                if m>budget:continue
                nextT,cost,u=move(T,j,gain)
                if mag(u)>8*S:
                    assert u[0]>8*S or u[1]<-8*S,('voltage',path,j)
                    continue
                tmp.append((path+(j,),nextT,budget-m,add(se,cost)))
        live=tmp
        h=k+1
        loss={p:v for p,_,_,v in live}
        assert len(loss)==len(live)
        winner=(a,)*h if h<=3 else (s,)+(a,)*3
        w=(s,)+(a,)*k
        assert all(cost[0]>loss[winner][1] for p,cost in loss.items() if p!=winner),('best',h)
        assert all(cost[0]>loss[w][1] for p,cost in loss.items() if p[0]!=a and p!=w),('other',h)
        values.append((len(loss),*[scale(loss[p],1,3*h) for p in (winner,w)]))
    U=T=t0
    for j in range(4 if extended else 3):
        if j<3:ew(T,a,40,tol=(1900,2000))
        if j==3:
            f=costs(T,40)
            assert f[a][0][0]-min(z[1] for z,m in f.values())>Q(20)[1]
        T,_,_=move(T,a,gain)
        first=a if j else s
        if j<3:
            ew(U,first,105,price=7521)
            ew(U,first,40,price=7521)
        if extended:
            ew(U,first,40,price=20000)
            ew(U,first,40,tol=(3600,3600))
        U,_,_=move(U,first,gain)
    return [v/S for v in sep],values
def band(lo,hi):
    return Q(lo)[0],Q(hi)[1]
def inspect(dl,dh,el,eh,extended=True):
    return check(band(F(dl,1000),F(dh,1000)),band(F(10000,eh),F(10000,el)),extended)
def demo():
    sep,results=inspect(3000,3000,10000,10000)
    print('nominal first separation',sep)
    for n,a0,w0 in results:print(n,math.sqrt(a0[1]/S),math.sqrt(w0[1]/S))
def cover(dl,dh,el,eh,extended):
    # Integer box edges are in 0.001 V and 0.0001 per unit.
    box=[(dl,dh,el,eh)]
    counts=0; gaps=[10**10]*3; minima=[10**9]*2
    L=[10**9]*3;U=[0]*3
    while box:
        u,v,p,q=box.pop()
        try:
            assert q-p<=20
            sep,data=inspect(u,v,p,q,extended)
            assert all(data[i][2][0]>data[i][1][1] for i in range(3))
        except AssertionError:
            if v-u<=1 and q-p<=1:
                print('Unresolved',u,v,p,q)
                raise
            if q-p<=1 or v-u>4*(q-p):
                m=(u+v)//2
                box.extend([(u,m,p,q),(m,v,p,q)])
            else:
                m=(p+q)//2
                box.extend([(u,v,p,m),(u,v,m,q)])
            continue
        counts+=1
        minima=[min(a,b0) for a,b0 in zip(minima,sep)]
        for i,(n,x,w) in enumerate(data[:3]):
            assert n==6+5*i
            # Fixed-point bounds on the difference of two positive square roots.
            gap=math.isqrt(w[0]*S)-math.isqrt(x[1]*S)-1
            assert gap>S//1000
            gaps[i]=min(gaps[i],gap/S)
            L[i]=min(L[i],math.sqrt(x[0]/S));U[i]=max(U[i],math.sqrt(x[1]/S))
    print('Covered',dl,dh,el,eh,extended,counts,'first margins',minima)
    print('RMSE gap (lower, rounded)',gaps,'optimal RMSE range',L,U)
if __name__=='__main__':
    demo()
    cover(2500,3500,9500,10500,False)
    cover(2500,3500,9750,10250,True)
