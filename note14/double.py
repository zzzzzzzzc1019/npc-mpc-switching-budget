"""Sharp local constant 2 when at most one turn-on is available."""
from scalar import *
from four import S
s=A.index((0,0,-1));a=A.index((1,0,-1));t=A.index((1,1,-1))
assert (s,a,t)==(12,21,24)
def box(d,h,strict=False):
    inv=sqrt3inv()
    e=[scale(add(Q(1),inv),5000),scale(diff(inv,Q(1)),5000),scale(inv,-10000)]
    e0=back(e)
    r=[scale(g,1,100) for g in rotate(e)]
    c=scale(diff(V,d),1,6)
    b=Q(F(3,25));xi=(add(b,h),b,diff(scale(b,-2),h))
    i=[scale(diff(add(v,times(scale(add(V,d),1,2756),j)),scale(diff(g,scale(c,z)),1,1378)),13780,13779)
       for v,j,g,z in zip(r,xi,e,(1,1,-2))]
    i3=scale(diff(diff(scale(i[2],1378),e0[2]),scale(diff(V,d),1,3)),660,13779*66+5)
    d0=diff(d,scale(i3,1,44))
    c0=scale(diff(V,d0),1,6)
    i0=[scale(add(diff(scale(x,1378),g),scale(c0,z)),10,13779) for x,g,z in zip(i,e0,(1,1,-2))]
    assert mag(d0)<8*S
    y,u=step(i0,d0,s,e0,V)
    assert all(q[0]<=p[1] and p[0]<=q[1] for p,q in zip(y+[u],i+[d]))
    rows={}
    for j,m in opts[s]:
        y,w=step(i,d,j,e,V)
        X=total(times(diff(x,v),diff(x,v)) for x,v in zip(y,r))
        Y=times(w,w)
        rows[j]=(X,Y,m,add(X,scale(Y,4,5)))
        assert mag(w)<8*S
    assert len(rows)==18 and [rows[j][2] for j in (s,a,t)]==[0,1,2]
    base=lambda j:rows[j][-1]
    assert base(t)[1]<base(a)[0] and base(a)[1]<base(s)[0]
    assert all(base(j)[0]>base(s)[1] for j in rows if j not in (s,a,t))
    assert all(add(base(j),Q(F(7000*m,600)))[0]>base(s)[1] for j,(_,_,m,_) in rows.items() if j!=s)
    L=diff(base(a),base(t));U=diff(base(s),base(t))
    assert 10*S<L[0] and L[1]<11*S and 21*S<U[0] and U[1]<22*S
    if strict:
        assert 1000*U[0]>1999*L[1]
        for ix in (0,1):
            assert 2*rows[a][ix][0]>rows[s][ix][1]+rows[t][ix][1]
    return diff(scale(rows[a][1],2),add(rows[s][1],rows[t][1]))
def check():
    lo,hi=F(3946,10000),F(3947,10000)
    h=Q(F(1,3))
    box((Q(lo)[0],Q(hi)[1]),h)
    assert box(Q(lo),h)[1]<0 and box(Q(hi),h)[0]>0
    for _ in range(32):
        mid=(lo+hi)/2
        a0,b0=box(Q(mid),h)
        if a0>0:hi=mid
        else:assert b0<0;lo=mid
    print('enclosure',lo,hi,'approx.',float(lo))
    for j in range(16):
        for i in range(16):
            d=tuple(Q(F(3947,10000)+F(i+k,160000))[k] for k in (0,1))
            h=tuple(Q(F(1,3)-F(1,100000)+F(j+k,3200000))[k] for k in (0,1))
            assert box(d,h,True)[0]>0
    print('256 strict boxes PASS')
if __name__=='__main__':check()
