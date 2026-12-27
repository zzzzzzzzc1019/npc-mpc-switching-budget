"""Isolate the two price-ranking pivots. Physical ell, not nominal gain."""
from band import F,Q,ceil,delta
from tube import forced,bracket,boundary
from endpoints import point,GRID
if not __debug__: raise RuntimeError("Enable assertions")
cases=[(90,7054,7020,1543,8,17,-1,delta),(105,7423,7008,2346,20,19,1,F(1,10**6))]
def root(v,q,e,k,t,j,side,width):
    case=(v,q,e,q,k,False)
    guards,end,count,h=forced(*case)
    actions={step:a for *_,step,a,b in guards}
    assert len(actions)==k-29 and end==k
    inner,_,outer,active=bracket(guards,side)
    assert active==(k,t,j)
    tie='closed' if t<j else 'open'
    assert boundary(guards,side,outer)==(*active,tie)
    ell0=F(e,10000)
    u=width/(ell0-width)
    row,=[z for z in guards if z[-3:]==active]
    a,A,sl,sr,c,*_=row
    # Rival minus the original action is strictly decreasing in
    # side*theta, all the way across the selected physical band.
    assert a>0 and u<=F(1,10000)
    assert (sr if side==1 else -sl)+5*c*u<0
    # Adapt Note 13's interval Newton refinement. Here the pivot changes
    # performance, so there is no assumption of a budget violation.
    B,C=(sl,sr) if side==1 else (-sr,-sl)
    m=-C-F(5*c*outer,Q); M=-B+F(5*c*outer,Q)
    assert 0<m<=M
    lo,hi=F(inner,Q),F(outer,Q)
    for _ in range(25):
        if (hi-lo)*GRID*1000<=1:break
        x=(lo+hi)/2
        vals=point(case,actions,active,side*x)
        corr=[v/y for v in vals for y in (m,M)]
        lo=max(lo,x+min(corr));hi=min(hi,x+max(corr))
        assert lo<=hi
    left,right=(lo*GRID)//1,-((-hi*GRID)//1)
    assert right-left==1 and inner*GRID<=left*Q<right*Q<=outer*GRID
    assert point(case,actions,active,F(side*left,GRID))[0]>0
    assert point(case,actions,active,F(side*right,GRID),'out')==q
    print('grid 1e22',left,right,'pivot',active)
    rad=lambda tick:abs(ell0/(1+side*F(tick,GRID))-ell0)
    small,big=rad(left),rad(right)
    assert 0<small<big<width
    x=10**18
    l=(small*x)//1;r=-((-big*x)//1)
    assert r-l==1
    print('radius times 10^18 between',l,r,'endpoint',tie,flush=True)
    return l,r,tie
if __name__=='__main__':
    for c in cases:root(*c)
