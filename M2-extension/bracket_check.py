"""Numerically independent check of explicit rational points around both roots.
Note 12's 10^70-scale centre and forward-error recurrence replace the Taylor
enclosures. These four points alone cannot prove that a radius is sharp.
"""
from pathlib import Path
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note12'))
import physical
from physical import trace
if not __debug__:raise RuntimeError('Assertions required')
def commands(n,j,q,offset):
    # Instrument the reference trace without changing its arithmetic.
    visits=[]
    old=physical.plant
    def log(x,d,s,e,ell):
        visits.append(s)
        return old(x,d,s,e,ell)
    try:
        physical.plant=log
        ell=F(j,10000)+F(offset,10**18)
        z=trace(F(n,100),100*ell,q,q)
    finally:
        physical.plant=old
    assert not z[2] and len(visits)==1+2*3970
    assert visits[2:-1:2]==visits[3::2]
    return visits[2::2],z

def split(n,j,q,x,k,before,after):
    center,_=commands(n,j,q,0)
    sign=1 if x>0 else -1
    a,u=commands(n,j,q,x)
    b,v=commands(n,j,q,x+sign)
    assert center==a and a[:k-30]==b[:k-30]
    assert (a[k-30],b[k-30])==(before,after)
    print('split',j,k,before,after,'M',u[3],v[3],'MSE ceilings',u[6],v[6])

def test(n,a,b,j,side,k,runner_hi):
    for h in (k,k+1):
        ell=F(j,10_000)+side*F(h,10**18)
        x,y=(trace(F(n,100),100*ell,q,q) for q in (a,b))
        assert not x[2] and not y[2] and y[6]<runner_hi-1
        if h==k:assert x[6]<runner_hi-1
        else:assert x[5]>runner_hi
        print(n,a,b,ell,'M and MSE ceilings',x[3],x[6],y[3],y[6])
if __name__=='__main__':
    test(90,7054,7051,7020,1,662201275585,4956730143995)
    test(105,7423,7339,7008,-1,941950359765,5139084175804)
    split(90,7630,7054,7271434585,3327,7,4)
    split(105,11871,7423,167808923,369,9,10)
    split(90,7020,7054,662201275585,1543,8,17)
    split(105,7008,7423,-941950359765,2346,20,19)
