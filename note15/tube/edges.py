"""Optional directed check on a small interval containing one binary decision.

The caller excludes all other obstructions. This module certifies the
single-plant predicate on both sides and the winner at exact equality.
"""
from fractions import Fraction as F
from pathlib import Path
import sys
if not __debug__:
    raise SystemExit("Assertions required")
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'confirm'))
import dualcheck as d


def gap(w,j,point):
    """Directed lower bound for score(j) minus score(w), positive scaling."""
    n,v,q = point
    return (j[2]-w[3])*n+(j[4]-w[5])*v+(j[1]-w[1])*q


def root(w,j,axis,fixed):
    """Score(j)-score(w) is numerator minus the parameter times denominator."""
    if axis=='v':
        nl = j[2]-w[3]+fixed*(j[1]-w[1])
        nh = j[3]-w[2]+fixed*(j[1]-w[1])
        dl,dh = w[4]-j[5],w[5]-j[4]
    else:
        nl = j[2]-w[3]+fixed*(j[4]-w[5])
        nh = j[3]-w[2]+fixed*(j[5]-w[4])
        dl = dh = w[1]-j[1]
    assert 0 < nl <= nh and 0 < dl <= dh
    return F(nl,dh),F(nh,dl)


def boundary(e,lo,hi,axis='v',fixed=7423,limit=5131853413636):
    """Use exact F inputs, real v or real q (not x). Fail closed on ambiguity.

    limit is the upper endpoint of an optimum enclosure [limit-1,limit]
    in units 10^-12. Commands are numbered in increasing ternary order.
    """
    assert axis in ('v','q') and 7000<=e<=13000 and 0<=lo<hi and fixed>=0
    assert not any(isinstance(t,float) for t in (lo,hi,fixed))
    ends = [d.ints(t,fixed) if axis=='v' else d.ints(fixed,t) for t in (lo,hi)]
    src = d.sources()
    ps = [0]
    for m in d.snap['on']:
        ps.append(ps[-1]+m)
    assert len(ps)==31 and F(d.snap['peak_prior'])<=8
    scale = 6000*d.SS//10**12

    def advance(x,h,s,chosen,k,ps,low,high):
        e0,e1,ref = src[k-30]
        x,h = d.step(x,h,s,e0,e)
        a,m = chosen[:2]
        y,r = d.step(x,h,a,e1,e)
        ps.append(ps[-1]+m//d.SS)
        assert len(ps)==k+2
        if ps[-1]-ps[max(0,k+1-2000)]>1777:
            return None,'M'
        for u,v in (h,r):
            if u>8*d.S or v< -8*d.S:
                return None,'V'
            assert max(abs(u),abs(v))<=8*d.S
        if k>=2000:
            a0,b0 = d.norm(y,ref)
            low += a0
            high += b0
            if low>limit*scale:
                return None,'R'
        return (x,h,a,low,high),None

    def finish(state,choice,k):
        history = ps.copy()
        for t in range(k,4000):
            x,h,s,low,high = state
            if t>k:
                row = d.cells(x,h,s,*src[t-30])
                choice = d.select(row,ends[0])
                assert all(gap(choice,j,p)>0 for j in row if j[0]!=choice[0] for p in ends)
            state,why = advance(x,h,s,choice,t,history,low,high)
            if why:
                return why,t
        assert state[-1]<=(limit-1)*scale
        return 'S',3999

    state = d.x0,d.h0,d.s0,0,0
    for k in range(30,4000):
        x,h,s,low,high = state
        row = d.cells(x,h,s,*src[k-30])
        w,j = (d.select(row,p) for p in ends)
        for win,p in zip((w,j),ends):
            assert all(gap(win,c,p)>0 for c in row if c[0]!=win[0])
        if w[0]==j[0]:
            state,why = advance(x,h,s,w,k,ps,low,high)
            assert not why
            continue
        # Exclude a third minimizer throughout the bracket, not just at its ends.
        for c in row:
            if c[0] in (w[0],j[0]):
                continue
            assert all(gap(z,c,p)>0 for z in (w,j) for p in ends)
        l,r = root(w,j,axis,fixed)
        assert lo<l<=r<hi
        left = finish(state,w,k)
        right = finish(state,j,k)
        assert (left[0]=='S') != (right[0]=='S')
        tie = min(w[0],j[0])
        return dict(e=e,k=k,left_cmd=w[0],right_cmd=j[0],lower=l,upper=r,
                    left=left,right=right,tie=tie,
                    included=(left if tie==w[0] else right)[0]=='S')
    raise ArithmeticError('No command exchange in the given interval')
