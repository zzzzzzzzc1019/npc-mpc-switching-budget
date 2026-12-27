"""A robust change of winner and its reversal, on two kinds of neighbourhoods."""
from band import F,cover,Q,ceil
from finite import all_known,bounds,upper,P,B,C,G
from tube import forced
if not __debug__:raise RuntimeError('Enable assertions')
width=F(1,10**7)
def block(e,p):
    n,q=p
    Z=cover(F(e,10),q,v100=n,radius=width)
    assert all(r[6]<=1777 and r[7]<=8000000000 for r in Z)
    val=min(r[-2] for r in Z),max(r[-1] for r in Z)
    print(e,n,q,*val,max(z[6] for z in Z),max(z[7] for z in Z),len(Z),flush=True)
    return val
def audit():
    L,U=bounds((z for z in all_known() if z[2] in G),[P,B])
    assert len(L)==95025
    p=upper(U[P],G);b=upper(U[B],G)
    assert p<min(v for a,v in L.items() if a!=P)
    # A performance-only switch. Bounds are uniform, including uncountable subsets.
    p1=block(7031,P);b1=block(7031,B)
    assert p1[0]>b1[1]>=b1[0]>b and b1[1]<min(v for a,v in L.items() if a not in (P,B))
    # Recovery by a performance change in a second band.
    p2=block(7037,P);b2=block(7037,B)
    assert p2[0]>p1[1] and b2[0]>p2[1]
    for a,f in sorted(L.items()):
        if a not in (P,B) and f<=p2[1]:
            assert block(7037,a)[0]>p2[1]
    # A different recovery caused by a voltage violation.
    p3=block(7019,P);c3=block(7019,C)
    assert p3[0]>p1[1] and c3[0]>p3[1] and p3[1]<min(v for a,v in L.items() if a not in (P,B,C))
    g,k,_,_=forced(90,7051,7019,7051,1433,True)
    ratio=width/(F(7019,10000)-width)
    w=ceil(ratio.numerator*Q,ratio.denominator)
    assert k==1433 and w*10000<=Q and g[-1][-2:]==(-1,-1)
    for a,A,lo,hi,c,*_ in g:
        assert a*Q**2-max(abs(lo),abs(hi))*w*Q-c*w*w>0
    print('verified both reversals',width)
if __name__=='__main__':audit()
