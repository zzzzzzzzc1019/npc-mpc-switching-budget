"""An exact local boundary in the (v,w) plane. No measured inputs."""
from proof_points import trace,status
from exact_row import *
sys.path.insert(0,str(d.parent/'m2_joint_r1'))
from early import clip
if not __debug__:raise RuntimeError()
def primedge():
    u=F(json.loads((d/'row_8531_96_100.json').read_text())['updated']['35']['all'][0]['lo_frac'])
    sc=trace(u,8531,7,35,1)
    x=c.start(0);s=22
    for k,a in enumerate(sc['actions']):
        if k==25:
            tab=c.predict(x,s,k)
            assert a==22 and s==18
            r=c.normalize(tuple(j-i for j,i in zip(tab[9],tab[22])))
            g,b,z=r
            assert b>0 and z<0 and (600*g+8531*z)*u.denominator+600*b*u.numerator==0
            return u,r
        x,s=c.run_step(x,s,k,7),a
def ceil(x):return -((-x.numerator)//x.denominator)
v0,R=primedge()
A,B,C=R
d0=F(-A,B);d1=F(-C,600*B)
def vline(q):return d0+d1*q
def linebox(n,eps):
    # Entire parallel band 0< v-L <= eps. All competitors of the reported
    # winners stay strictly worse inside the band (lower edge can be tied).
    lo=F(0);hi=F(10**6)
    for plant in (7,10,13):
        x=c.start(0);s=22
        path=trace(v0,8531,plant,n,1)
        assert path['first_excess'] is None
        for k,a in enumerate(path['actions']):
            tab=c.predict(x,s,k)
            for j,val in tab.items():
                if j==a:continue
                g,b,z=[r-i for r,i in zip(val,tab[a])]
                intercept=g+b*d0+min(0,b)*eps
                slope=b*d1+F(z,600)
                if slope>0:lo=max(lo,-intercept/slope)
                elif slope<0:hi=min(hi,-intercept/slope)
                else:assert intercept>0 or intercept==0 and (b>0 or j>a)
            x,s=c.run_step(x,s,k,plant),a
    return lo,hi
def reject(l,r,n):
    region=c.cut(c.ROOT,(-l,0,600),False)
    region=c.cut(region,(r,0,-600),False)
    region=c.cut(region,tuple(-j for j in R),False)
    assert region
    parts=[region];log=[]
    for p in [7,10,13]:
        parts,cnt,h=clip(p,n,parts,16000)
        log.append(dict(plant=p,visits=cnt,h=h,remain=len(parts)))
        if not parts: break
    return log
def analyze():
    out=dict(v_coeff=str(d0),code_coeff=str(d1),w_coeff=str(d1*10**6),
             formula_float=[float(d0),float(d1*10**6)],bands=[])
    print('L',out['formula_float'])
    for h in [35,96]:
        for eps in (F(1,10**6),F(1,10**3)):
            lo,hi=linebox(h,eps);l=lo.__floor__()+1;r=ceil(hi)-1
            print(h,eps,'q inner',l,r,float(lo),float(hi),flush=True)
            if l>8531 or r<8531:continue
            test=reject(l,r,35);print(test,flush=True)
            if test[-1]['remain']>0:continue
            out["bands"].append(dict(h=h,eps=str(eps),q=[l,r],trace=test,
                first_code_q8531=(vline(8531)*10**6).__floor__()+1))
    (d/'edge.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':analyze()
