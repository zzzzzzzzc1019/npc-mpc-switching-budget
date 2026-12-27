"""Factor three in an actual one-decision algebraic NPC family.
Exact equation via IVT, and an independent no-tie rectangle. No MAT inputs.
"""
from scalar import *
from four import S
s=A.index((-1,0,0));a=A.index((-1,1,1));t=A.index((0,1,1))
assert (s,a,t)==(4,8,17)
def data(c):
    z=math.isqrt(200000000*S*S//3)
    e=[(z,z+1),scale((z,z+1),-1,2),scale((z,z+1),-1,2)]
    r=[scale(x,1,100) for x in rotate(e)]
    i=[scale(diff(diff(b,scale(g,1,1378)),scale(add(Q(1),c),18000*h,3*2756)),13780,13779)
       for b,g,h in zip(r,e,[2,-1,-1])]
    return e,r,i,scale(i[0],1,44)
def psi(c,d):
    delta=scale(d,1,18000)
    return diff(scale(diff(Q(1),times(delta,delta)),3),times(c,diff(Q(6),scale(delta,2))))
def rectangle(c,d,strict):
    e,r,i,I=data(c)
    # Preimage of one latched tick under (-1,0,0).
    e0=back(e)
    ia=scale(diff(diff(scale(i[0],1378),e0[0]),scale(diff(V,d),1,3)),660,13779*66+5)
    d0=diff(d,scale(ia,1,44))
    i0=[ia]+[scale(add(diff(scale(b,1378),g),scale(diff(V,d0),1,6)),10,13779)
             for b,g in zip(i[1:],e0[1:])]
    assert mag(d0)<8*S and mag(d)<8*S and I[0]>0
    y,w=step(i0,d0,s,e0,V)
    for u,v in zip(y+[w],i+[d]):assert u[0]<=v[1] and v[0]<=u[1]
    rows={}
    for j,m in opts[s]:
        y,w=step(i,d,j,e,V)
        X=total(times(diff(b,h),diff(b,h)) for b,h in zip(y,r))
        Y=times(w,w)
        rows[j]=(X,Y,m,add(X,scale(Y,4,5)))
        assert mag(w)<8*S
    assert len(rows)==18 and [rows[j][2] for j in (s,a,t)]==[0,2,3]
    base=lambda j:rows[j][-1]
    assert base(t)[1]<base(a)[0] and base(a)[1]<base(s)[0]
    assert all(base(j)[0]>base(s)[1] for j in rows if j not in (s,a,t))
    # Price witness n=80, q=4000. E witness epsilon=.0005.
    assert all(add(base(j),Q(F(4000*m,600)))[0]>base(s)[1] for j,(_,_,m,_) in rows.items() if j!=s)
    L=diff(base(a),base(t));U=diff(base(s),base(t))
    assert 39*S<10*L[0] and L[1]<4*S and 11*S<U[0] and U[1]<12*S
    if strict:
        assert psi(c,d)[0]>0 and diff(scale(d,2),scale(I,3))[0]>0
        assert 1000*U[0]>2998*L[1]
        for ix in (0,1):
            assert 3*rows[a][ix][0]>rows[s][ix][1]+2*rows[t][ix][1]
    return U[0]/L[1]
def curve(c):
    d=scale(data(c)[-1],3,2)
    return psi(c,d)
def check():
    lo=F(1,2);hi=F(50003,100000)
    c=(Q(lo)[0],Q(hi)[1])
    d=scale(data(c)[-1],3,2)
    assert curve(Q(lo))[0]>0 and curve(Q(hi))[1]<0
    rectangle(c,d,False)
    for _ in range(41):
        m=(lo+hi)/2
        a0,b0=curve(Q(m))
        if a0>0:lo=m
        else:assert b0<0;hi=m
    print('root enclosure',lo,hi, 'approx.',float(lo))
    out=[]
    for j in range(16):
        for h in range(16):
            c=tuple(Q(F(1,2)+F(k,1600000))[i] for i,k in enumerate((j,j+1)))
            d=tuple(Q(F(23591,10000)+F(k,80000))[i] for i,k in enumerate((h,h+1)))
            out.append(rectangle(c,d,True))
    print('closed subboxes',len(out),'ratio lower (for display)',min(out))
if __name__=='__main__':check()
