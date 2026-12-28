"""Witness count as a function of the lower bound. Entry point: cross.py."""
from cross import *

def staircase(swept):
    details=[]
    def at(point,e4,poly):
        ans,_=replay(*point,e4,[(fixed(x),y) for x,y in poly])
        details.append(ans)
        return ans[3],ans[4]
    t1=at(left,7035,[left,bottomRight,right,topLeft])
    z0,z1=(1048500,7422),(1048600,7424)
    t2=at(opt,7006,[z0,bottomRight,right,z1])
    u=at(left,7019,[left,z0,z1,topLeft])
    assert t1[1]<t2[0]<t2[1]<u[0]<u[1]<5131853413635
    # The same upper bounds stay valid on a larger rectangle.
    l,r,a,d=map(F,['1.046755','1.050169','7421.436','7424.8'])
    z0,z1=(F('1.0485'),a),(F('1.0487'),d)
    for point,e4,poly,goal in [
         (left,7035,[(l,a),(l,d),(r,a),(r,d)],t1),
         (opt,7006,[(r,a),(r,d),z0,z1],t2),
         (left,7019,[(l,a),(l,d),z0,z1],u)]:
        ans,_=replay(*point,e4,poly)
        assert (ans[3],ans[4])==goal
        details.append(ans)
    with (here/'threshold_cells.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(cols);w.writerows(details)
    # A single witness must cover the opposite corner pair.
    assert {e for e,b,k,m,v,s in swept if b==1 and s>=t1[0]}=={7035}
    # The two possible witnesses above t2 must have these scenarios.
    hardgeo={7048:right,7018:right,7055:mid,7042:bottomRight,
             7123:mid,7056:bottomRight,7023:bottomRight}
    upper={7038,7033,7011,7006,7073,7019}
    assert {e for e,b,k,m,v,s in swept if b==0 and s>=t2[0]}==set(hardgeo)|{7006}
    assert {e for e,b,k,m,v,s in swept if b==2 and s>=t2[0]}==upper
    # A single-scenario prefix witness with T>t2 cannot contain these pairs.
    incompatible=[]
    def cannot(e,a,b):
        k,m,v,s=prefix(e,[a,b])
        assert k<4000 and m<=1777 and v<=8000000000 and s<t2[0]
        incompatible.append([e,*a,*b,k,m,v,s])
    for e,adversary in sorted(hardgeo.items()):
        cannot(e,opt,left)
        cannot(e,opt,topLeft)
        cannot(e,opt,adversary)
    for e in sorted(upper):
        for p in [mid,bottomRight,right]:
            cannot(e,left,p)
    with (here/'incompatible.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow('e4 v6A qA v6B qB splitK maxM upperD9 upperPrefix12'.split())
        w.writerows(incompatible)
    return [f'One and two witness thresholds in units 1e-12 MSE: {t1}, {t2}.',
            f'{len(incompatible)} incompatible pairs confirmed. Largest prefix upper12={max(x[-1] for x in incompatible)}.']
