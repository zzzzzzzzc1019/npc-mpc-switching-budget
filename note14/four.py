"""A 10 kV, 1 MW reference, nominal NPC, one remaining turn-on.
Outward rational interval check for every d in [7, 7.75] V and H <= 4.
No simulation samples used. See four.md for controller and history scope.
"""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'note6'))
from verify import (S,F,A,opts,enclose as Q,add,diff,mag,scale,times,total,step,rotate)
if not __debug__:raise RuntimeError('Assertions required')
V=Q(18000)
zero=A.index((0,0,0));a=A.index((-1,0,0));b=A.index((0,-1,0))
c=A.index((0,0,-1));y=A.index((0,1,0));ab=A.index((-1,1,0))
def begin(d):
    t=math.isqrt(50000000*S*S)
    e=[Q(0),(-t-1,-t),(t,t+1)]
    r=[scale(g,1,100) for g in rotate(e)]
    i=[scale(diff(add(v,Q(F(18000*j,5512))),scale(g,1,1378)),13780,13779)
       for v,j,g in zip(r,(-2,5,-3),e)]
    return i,d,zero,e,r
def advance(state,j):
    i,d,s,e,r=state
    m=dict(opts[s])[j]
    cmv=scale(add(scale(V,sum(A[j])),scale(d,sum(map(abs,A[j])))),1,6)
    z,w=step(i,d,j,e,V)
    sq=total(times(diff(u,v),diff(u,v)) for u,v in zip(z,r))
    X=scale(sq,2756**2,18000**2)
    vec=(X,times(w,w),Q(m),scale(times(cmv,cmv),1,3000**2))
    return (z,w,j,rotate(e),rotate(r)),vec,sq
def ok(vec,rem):
    for (l,h),limit in zip(vec[1:],(64,rem,1)):
        if l>limit*S:return False
        assert h<=limit*S,(l/S,h/S,limit)
    return True
def unique(X,target):
    assert target in X and all(X[target][1]<v[0] for i,v in X.items() if i!=target)
def one_update(d):
    """One update realizes the best unfiltered path for H=3,4.
    A common fixed W or fixed E parameter cannot realize it."""
    st=begin(d);Z=[]
    for k,t in enumerate((zero,zero,a,a)):
        Z.append({j:advance(st,j)[1] for j,m in opts[st[2]]})
        f={j:add(scale(z[0],18000**2,2756**2*10000),scale(z[1],1,50000)) for j,z in Z[k].items()}
        for common in (0,1):
            # lambda_v=0.20, lambda_sw=0.12 then 0.02. Optional 0.0001*C
            scores={j:total([val,scale(Z[k][j][2],6 if k<2 else 1,300),
                             scale(Z[k][j][3],common,10000)]) for j,val in f.items()}
            unique(scores,t)
        # E3: relative to minimum of f with the same base weight.
        eps=Q(F(35 if k<2 else 4,1000))
        gmin=(min(z[0] for z in f.values()),min(z[1] for z in f.values()))
        assert f[t][1]<=add(gmin,eps)[0]
        assert all(v[0]>add(gmin,eps)[1] for j,v in f.items() if Z[k][j][2]<Z[k][t][2])
        unique({j:v for j,v in f.items() if Z[k][j][2]==Z[k][t][2]},t)
        st=advance(st,t)[0]
    def gap(k,i,j):return [diff(u,v) for u,v in zip(Z[k][i],Z[k][j])]
    # No constant nonzero nonnegative weight vector, including with CM cost.
    gaps=[add(v,scale(w,101,100)) for v,w in zip(gap(0,zero,y),gap(2,a,zero))]
    assert all(u>0 for u,v in gaps)
    # For a fixed E3 threshold, the same-class comparison forces alpha<0.02.
    dx,dy=gap(2,a,y)[:2]
    assert dy[0]>0 and add(dx,scale(dy,1,50))[0]>0
    dx,dy=gap(0,zero,y)[:2]
    assert dy[0]>0 and dx[0]>4*S
    z=Z[2][zero]
    assert add(z[0],scale(z[1],1,50))[1]<4*S
def no_updates(d):
    st=begin(d);Z=[]
    for k in range(4):
        X={j:advance(st,j)[1] for j,m in opts[zero]}
        Z.append(X)
        f={j:add(scale(z[0],18000**2,2756**2*10000),scale(z[1],1,50000)) for j,z in X.items()}
        unique({j:add(v,scale(X[j][2],1,50)) for j,v in f.items()},zero)
        assert f[zero][1]<=min(z[0] for z in f.values())+35*S//1000
        st=advance(st,zero)[0]
    # 000 and (-1,1,-1) give exactly the same voltage, by the zero current sum.
    assert diff(Z[0][zero][0],Z[0][A.index((-1,1,-1))][0])[0]>7*S
    for k in (2,3):
        def dv(t,j,r):return diff(Z[t][j][r],Z[t][zero][r])
        for r in range(4):
            assert diff(scale(dv(k,a,r),101,100),dv(0,y,r))[0]>0
        dx,dy=[diff(Z[k][a][r],Z[k][y][r]) for r in range(2)]
        assert dy[0]>0 and add(dx,scale(dy,1,8))[0]>0
        assert Z[k][zero][0][1]<3*S
        assert Z[k][zero][1][1]-min(z[1][0] for z in Z[k].values())<24*S
def check(d):
    one_update(d)
    no_updates(d)
    st=begin(d)
    trees=[((),st,1,Q(0))]
    gmin=[]
    # Necessity of each first decision limit, then two independent obstructions.
    for k in range(3):
        X={j:advance(st,j)[1] for j,_ in opts[zero]}
        assert len(X)==27
        if k==0:
            feas={j:z[0] for j,z in X.items() if ok(z,1)}
            assert set(feas)=={zero,a,b}
            unique(feas,a)
            for drop,j in enumerate((c,ab,y),1):
                assert X[j][0][1]<X[a][0][0]
                for h,limit in enumerate((64,1,1),1):
                    l,u=X[j][h]
                    assert (l>limit*S if h==drop else u<=limit*S)
        if k<2:
            # Weighted family: even changing all weights at every step cannot help.
            # Independent convex comparison, only used as a separating witness.
            r=F(1,3) if k==0 else F(9,20)
            gap=[diff(v,add(scale(w,r.denominator-r.numerator,r.denominator),
                            scale(t,r.numerator,r.denominator)))[0]
                 for v,w,t in zip(X[a],X[zero],X[ab])]
            assert min(gap)>0,(k,gap)
            gmin.append(min(gap)/S)
            # E3: +e2 is better than -e1 on both base terms with equal m.
            assert all(X[y][u][1]<X[a][u][0] for u in (0,1))
        else:
            # At decision 2, -e1 is strictly supported if both earlier commands were zero.
            val={j:add(z[0],scale(z[2],4,5)) for j,z in X.items()}
            unique(val,a)
            # A scalar E3 tolerance equal to 1 normalized X unit works as well.
            lo=min(z[0][0] for z in X.values());up=min(z[0][1] for z in X.values())
            assert X[zero][0][0]>up+S and X[a][0][1]<lo+S
            unique({j:z[0] for j,z in X.items() if z[2]==Q(1)},a)
        st=advance(st,zero)[0]
    inc=[]
    for h in range(1,5):
        new=[]
        for path,state,rem,cost in trees:
            for j,m in opts[state[2]]:
                if m>rem:continue
                child,vec,se=advance(state,j)
                if ok(vec,rem):
                    new.append((path+(j,),child,rem-m,add(cost,se)))
        trees=new
        full={path:u for path,_,_,u in trees}
        assert len(full)==2*h+1 and len(trees)==len(full)
        # A legal nonzero action costs one turn-on. It must then be held.
        assert set(full)=={(zero,)*h}|{(zero,)*j+(t,)*(h-j) for j in range(h) for t in (a,b)}
        restricted={p:u for p,u in full.items() if a not in p[:2]}
        greedy=(a,)*h
        hard=(zero,)*(h==4)+(a,)*(h-(h==4))
        soft=(zero,)*min(h,2)+(a,)*max(h-2,0)
        unique(full,hard);unique(restricted,soft)
        if h>=3:
            # Holding after the last switch can be enforced by the change penalty.
            state=begin(d)
            for k,j in enumerate(soft):
                if k!=2:
                    vv={t:add(z[0],scale(z[2],1000)) for t,m in opts[state[2]]
                        for z in [advance(state,t)[1]]}
                    unique(vv,j)
                    assert j==state[2]
                state=advance(state,j)[0]
        if h==4:assert full[soft][1]<full[greedy][0]
        unique({p:u for p,u in full.items() if a not in p},(zero,)*h)
        inc.append(tuple(scale(full[p],1,3*h) for p in (hard,soft,greedy,(zero,)*h)))
    return gmin,inc
def run():
    groups=[check((Q(F(i,100))[0],Q(F(i+1,100))[1])) for i in range(700,775)]
    print('Minimum separating margins (display only)',[min(r[0][k] for r in groups) for k in (0,1)])
    mid=check(Q(F(29,4)))[1]
    for j in range(4):
        print('H',j+1,'global / best unfiltered W or E / greedy hard filter / fixed W or E')
        for t in range(4):
            l=min(g[1][j][t][0] for g in groups)
            h=max(g[1][j][t][1] for g in groups)
            print(' ',math.sqrt(mid[j][t][1]/S),'range (rounded)',math.sqrt(l/S),math.sqrt(h/S))
if __name__=='__main__':run()
