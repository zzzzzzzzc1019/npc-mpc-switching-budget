"""Independent outward interval arithmetic at selected concrete prices."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
src=root.parent/'note6'
sys.path.insert(0,str(src))
from verify import read,step,rotate,diff,total,times,scale,add,enclose,opts,mag,F,S
if not __debug__:raise RuntimeError('enable assertions')
def repeat(n,q,ell,rad=F(0)):
    x,d,s,e,r,V,ms,peak=read()
    gain=enclose(100/(F(ell)+rad))[0],enclose(100/(F(ell)-rad))[1]
    peak=max(peak,mag(step(x,d,s,e,V,gain)[1]))
    pen=enclose(F(q,600))
    sq=(0,0)
    for j in range(30,4000):
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        u,y=step(x,d,s,e,V)
        scores=[]
        for t,m in opts[s]:
            xp,dp=step(u,y,t,ne,V)
            err=[diff(a,b) for a,b in zip(xp,ref)]
            g=add(total(times(z,z) for z in err),scale(times(dp,dp),n,100))
            a,b=add(g,scale(pen,m))
            scores.append((b,a,t,m))
        x,d=step(x,d,s,e,V,gain);e=ne
        h,_,s,m=min(scores)
        if any(a<=h for b,a,t,k in scores if t!=s):return 'unknown',j
        ms.append(m)
        xa,da=step(x,d,s,e,V,gain)
        peak=max(peak,mag(da))
        if j>=2000:
            err=[diff(a,b) for a,b in zip(xa,ref)]
            sq=add(sq,total(times(z,z) for z in err))
    pref=[0]
    for m in ms:pref.append(pref[-1]+m)
    M=max(pref[i+2000]-pref[i] for i in range(2001))
    return M,peak/S,sq[0]//(6000*S//10**12),-(-sq[1]//(6000*S//10**12))
if __name__=='__main__':
    tiny=repeat(80,6811,F(1292,10),F(1,10**9))
    assert tiny[0]==1779 and tiny[1]<8
    print('ell = 1.292 +/- 1e-11',tiny)
    region=repeat(55,6288,129,F(1,10**9))
    assert region[0]==1783 and region[1]<8
    print('ell = 1.29 +/- 1e-11',region)
    for v,q,ells in [(55,6288,(70,100,129,130)),(45,4888,(100,)),(80,5587,(70,100,130))]:
        for ell in ells:
            z=repeat(v,q,ell)
            print(v,q,ell,z,flush=True)
            assert z[0]!='unknown' and ((z[0]>1777)==(ell==129 or (v==80 and ell==130)))
