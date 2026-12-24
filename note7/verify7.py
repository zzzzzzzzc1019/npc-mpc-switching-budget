"""Regenerate note 7 from the note 6 seed. Standard library, assertions mandatory."""
from tube import *
from math import prod
unit23=5*D//2**23
start=F('0.7')
def ell(t):return start+F(t,10**8)
def code(x):
    y=F(x)*unit23
    assert y.denominator==1
    return int(y)
def replay(w,r):
    state=initial
    res={}
    for j,t in enumerate(w,30):
        choice=next(s for s in steps(state,j,r) if s[0]==t)
        res[j]=choice[2]
        state=choice[4]
    return res
def forced(a,b):
    return a[0]>=b[1] or b[0]>=a[1]
def score_at(info,j,a,b,idx=3):
    P,s,t,g,h=info
    u=(1/b-g)/h;v=(1/a-g)/h
    assert -1<=u<=v<=1
    domain=box(u)[0],box(v)[1]
    def eval_poly(poly):
        x=poly[-1]
        for c in reversed(poly[:-1]):x=plus(c,mul(x,domain))
        return x
    X=list(map(eval_poly,P))
    return next(steps((X[:3],X[3],s),j,F(1),target=t))[idx]
def tubes(n):
    """Split actual L into 4 closed pieces. Refine six scores on 200 smaller cells."""
    boxes=[];logs=[];cells=[];peaks=[];win=[];gap=[]
    mse=[]
    for a in range(0,200,50):
        sp={};log=[]
        errors=[]
        seq,p,m=check(n,ell(a),ell(a+50),trace=log,special=sp,errors=errors)
        assert len(errors)==2000
        mse.append(total(errors))
        for i in range(a,a+50):
            cells.append({j:score_at(info,j,ell(i),ell(i+1)) for j,info in sp.items()})
            if n==2:
                outer={j:score_at(info,j,ell(i),ell(i+1),2) for j,info in sp.items()}
                for j,k in [(436,587),(587,1061),(1061,1283)]:
                    assert forced(outer[j],outer[k])
                left=outer[1744][0]
                right=outer[3680][1]
                if code(12762)<left and right<code(12763):
                    gap.append(i)
        boxes.append(seq);logs.append(log);peaks.append(p);win.append(m)
    assert max(win)==min(win)==1569
    if n==2:
        print("excluded 23-bit closed cells [i,i+1]",gap)
        assert set(range(127,134)).issubset(gap)
    x={j:(max(z[1] for z in g),min(z[2] for z in g))
       for j,g in enumerate(zip(*boxes),30)}
    for j in cells[0]:
        x[j]=(max(p[j][0] for p in cells),min(p[j][1] for p in cells))
    counts=z['on']+[r[3] for r in logs[0]]
    assert len(counts)==4000 and sum(z['on'])==23
    lower,k=max((min(t[1] for t in g),g[0][0]) for g in zip(*logs))
    print('path',n,'peak',lower/S,max(peaks)/S,'lower at',k,'total',sum(counts),'window',max(win))
    print('tracking RMSE display', (min(p[0] for p in mse)/(6000*S))**0.5,
          (max(p[1] for p in mse)/(6000*S))**0.5)
    if n==1:assert max(p[1] for p in mse)<6000*S*F('2.347553')**2
    else:assert min(p[0] for p in mse)>6000*S*F('2.360769')**2
    save('mse'+str(n),[dict(piece=i,L=l,U=u) for i,(l,u) in enumerate(mse)])
    save('word'+str(n),[dict(j=j,t=t,L=x[j][0],U=x[j][1]) for j,t in enumerate(loadword(n),30)])
    return x,cells,lower,max(peaks),sum(counts)
def applies(J,k,l,c):
    v=code(c)
    return all(J[j][0]<=v<J[j][1] for j in range(k,l))
def fit(J,codes,cuts=(30,587,698,1283,4000),rad=6300):
    assert len(cuts)==len(codes)+1 and cuts[0]==30 and cuts[-1]==4000
    d=F(rad,10**9)
    for c,s,e in zip(codes,cuts,cuts[1:]):
        assert F('.001522')-d<=F(c)/2**23<=F('.001524')+d
        assert s<e and applies(J,s,e,c),(s,e,c)
def band(cells,i):
    # Two inner bounds only. Check the remaining constraints separately.
    return cells[i][1744][0],cells[i][3680][1]
def table(J,cells,c,u,v):
    assert applies(J,30,587,12837) and applies(J,587,698,12715) and applies(J,698,1283,12820)
    for j in range(1283,4000):
        if j not in (1744,3680):assert applies(J,j,j+1,c)
    for i in range(u,v):
        for j in (1744,3680):assert applies(cells[i],j,j+1,c),(c,i,j)
    assert 12715<=c<=12837
def selector(J,cells,bits,radius,thresholds,values):
    # On each closed cell the possible observation is an interval.
    # Test every intersected bin, including both choices at a boundary.
    cuts=[-radius]+thresholds+[200+radius]
    assert len(cuts)==len(values)+1 and cuts==sorted(cuts)
    seen=[False]*200
    for a,b,c in zip(cuts,cuts[1:],values):
        assert (F(c)*2**(bits-23)).denominator==1
        idx=[i for i in range(200) if i-radius<=b and i+1+radius>=a]
        table(J,cells,c,min(idx),max(idx)+1)
        for i in idx:seen[i]=True
    assert all(seen)
    print('bank',bits,radius,thresholds,len(values))

def test():
    # R01-03. Ruling out on supersets of admissible tables, no grid pruning.
    assert not assess('.7','6530',2,'K2')
    assert len(assess('.7','6300',3,'K3'))==3
    assert not assess('.7','6530',None,'cap436',F(25673,2**24),436)
    assert not assess('.7','6248',None,'narrow',F(821545,2**29),436)
    assert not assess('.699999','6530',None,'stress',F(12838,2**23),436)
    w,v=loadword(1),loadword(2)
    assert next(i for i,(a,b) in enumerate(zip(w,v),30) if a!=b)==3680
    assert (w[3650],v[3650])==(5,2)
    # R04. Outer constraints hold for every timing, even off grid.
    O=[replay(v,ell(i)) for i in (0,130,200)]
    pairs=[(436,587),(587,1061),(1061,1283)]
    for p in O:
        assert all(forced(p[j],p[k]) for j,k in pairs)
    assert forced(O[2][1744],O[0][3680])
    bounds=[(p[1744][0],p[3680][1]) for p in O]
    for l,u in bounds: print('necessary final range',l/unit23,u/unit23)
    # R05. Closed continuous interval, one common table.
    X,cx,lx,ux,mx=tubes(1)
    Y,cy,ly,uy,my=tubes(2)
    assert ly-ux>F('0.030972')*S and (mx,my)==(3092,3100)
    # R06. A three-change schedule vs B four, same physical budget.
    fit(X,[12837,12715,12820,12770])
    for t in (1745,3680):
        fit(Y,[12837,12715,12820,12770,12761],(30,587,698,1283,t,4000))
    # R07. Each range below works for every joint choice of cuts.
    for c,s,e in [(12837,30,587),(12715,527,698),(12820,588,1283),(12770,1074,4000)]:
        assert applies(X,s,e,c)
    print('at least',prod([61,111,210]),'schedules for A')
    # R08. At 22 bits only even codes exist. At 21 bits codes are multiples of 4.
    assert F(12836,2**23)<F(25673,2**24)
    assert F(12840,2**23)>F('.00153053')
    fit(X,[12838,12714,12820,12770],rad=6530)
    fit(Y,[12838,12714,12820,12770,12760],(30,587,698,1283,3680,4000),6530)
    for cs in ([12837,12715,12820,12770,12761],[12838,12714,12820,12770,12760]):
        assert all(abs(F(c,2**23)-F('.001523'))<=F(cs[0],2**23)-F('.001523') for c in cs)
    # R09. No 23-bit three-update table for B even at a single known ratio.
    assert code(12762)<bounds[1][0]<bounds[1][1]<code(12763)
    # R10. A whole closed gap, using outward pointwise bounds at BOTH decisions.
    # The outer checks for the gap are in tubes(). The two inner checks
    # show feasibility on closed intervals to its left and right.
    table(Y,cy,12762,0,110)
    table(Y,cy,12763,150,200)
    # R11. On quarter codes three disjoint necessary sets. Coarser half codes too.
    allowed=[set(range(-(-l//(unit23//4)),(u-1)//(unit23//4)+1)) for l,u in bounds]
    assert all(allowed) and all(not a&b for i,a in enumerate(allowed) for b in allowed[:i])
    print('necessary quarter-grid sets',list(map(sorted,allowed)))
    table(Y,cy,F('12762.5'),108,160)
    # R12. Two eighth-grid tables suffice. The outer pair rules out one.
    table(Y,cy,12762,0,125)
    table(Y,cy,F('12762.875'),119,200)
    # R13. Selector index is only assumed available before initialization.
    # A threshold at 122 with +/- 3 units of measurement error suffices.
    selector(Y,cy,26,3,[122],[12762,F('12762.875')])
    for bits in (24,25):
        selector(Y,cy,bits,0,[95,153],[12762,F('12762.5'),12763])
    # R15. If error in i can reach 6, i=116 and 127 can return the same
    # observation 122. A two-table bank is forced into the extreme classes.
    OL=replay(v,ell(116))[3680][1]
    OR=replay(v,ell(127))[1744][0]
    print('indistinguishable pair',OL/unit23,OR/unit23)
    assert OL<code('12762.875') and OR>code(12762)
    assert bounds[0][1]<code('12762.125') and bounds[2][0]>code('12762.75')
    # R16. Thresholds 95 and 153 suffice at 24 bits for error 6.
    table(Y,cy,12762,0,101)
    table(Y,cy,F('12762.5'),89,159)
    table(Y,cy,12763,147,200)
    for bits in (24,25,26):
        selector(Y,cy,bits,6,[95,153],[12762,F('12762.5'),12763])
    # R17. Threshold 117 suffices at 27 bits, even for error 6.
    table(Y,cy,12762,0,123)
    table(Y,cy,F('12762.8125'),111,200)
    selector(Y,cy,27,6,[117],[12762,F('12762.8125')])
    # R14. At the narrower radius the next code fits for the whole interval.
    assert F('.001530248')*2**29//1==821545
    fit(X,[F(1643091,128),F(1627616,128),12820,12770],rad=6248)
    fit(Y,[F(1643091,128),F(1627616,128),12820,12770,12761],(30,587,698,1283,3680,4000),6248)
    save('tail',[dict(i=i,innerL=band(cy,i)[0],innerU=band(cy,i)[1]) for i in range(200)])
    print('verified; ticks per code',unit23)
if __name__=='__main__':test()
