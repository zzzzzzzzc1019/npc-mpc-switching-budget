"""Apply the W-record proposals to the reduced model, as a portability test."""
from fractions import Fraction as F
import orbit,sweep
def run():
    sweep.U=10000*sweep.S//10**6
    for v,w,inverse,control in [('0.4',5000,4979,4997),('0.8',6000,5587,6007),
                                ('1.5',8000,7102,7994)]:
        sweep.vnum,sweep.vden=F(v).numerator,F(v).denominator
        for q in (w,inverse,inverse-1,control):
            p=sweep.trial(q)
            a=orbit.evaluate(q,10**6,F(v),proposal=p[8])
            assert a==(p[1],p[8],p[10],p[11],p[9],p[2],p[3],p[4],p[5])
            print(v,q,p[1],p[3]/10**9,format((p[5]/10**12)**0.5,'.8f'),
                  p[8],'cell',p[6:8],flush=True)

from sweep import read,source,step,opts,diff,total,times,add,scale,S,peak
def cell(q,den=10**6,v=F(4,5)):
    i,d,s,_,_,V,old,p=read()
    ms=old.copy()
    opposite=11173-q
    alt=old.copy()
    anchors=[]
    path=[]
    for k,(e,ne,ref) in enumerate(source(),30):
        u,h=step(i,d,s,e,V)
        G=[]
        for t,m in opts[s]:
            pred,z=step(u,h,t,ne,V)
            err=[diff(a,b) for a,b in zip(pred,ref)]
            se=total(times(a,a) for a in err)
            a,b=add(se,scale(times(z,z),v.numerator,v.denominator))
            G.append((a,b,t,m))
        a,b,t,m=min(G,key=lambda r:6*r[0]*den+r[3]*10000*S*q)
        for lo,hi,j,n in G:
            if j==t:continue
            assert 6*b*den+m*10000*S*q<6*lo*den+n*10000*S*q
            if n==m:continue
            if n>m:bot,top=(a-hi)*(6//(n-m)),(b-lo)*(6//(n-m))
            else:bot,top=(lo-b)*(6//(m-n)),(hi-a)*(6//(m-n))
            anchors.append((n>m,bot,top,k,s,t,j,m,n))
        # Direct frozen test at the other endpoint, using four class scores.
        cls=[(min(6*l*den+j*10000*S*opposite for l,b,r,j in G if j==z0),
              min(6*b*den+j*10000*S*opposite for l,b,r,j in G if j==z0)) for z0 in range(4)]
        winner=min(range(4),key=lambda z0:cls[z0][1])
        assert all(j==winner or cls[j][0]>cls[winner][1] for j in range(4))
        alt.append(winner)
        ms.append(m);path.append(t)
        i,d,s=u,h,t
    L=max(p[1] for p in anchors if p[0])
    R=min(p[2] for p in anchors if not p[0])
    left=[p for p in anchors if p[0] and p[2]>=L]
    right=[p for p in anchors if not p[0] and p[1]<=R]
    assert len(left)==len(right)==1
    for p in [left[0],right[0]]:
        print(q,peak(ms),p[0], p[1]/(10000*S), (p[2]-p[1])/(10000*S),p[3:])
    return path,left[0],right[0],ms,alt
def boundary():
    a,l,r,ma,fa=cell(5586)
    b,ll,rr,mb,fb=cell(5587)
    d=10000*S
    assert peak(ma)==1780 and peak(mb)==1771
    assert peak(fb)==1771 and peak(fa)>1777
    assert l[2]*10**6<5586*d and rr[1]*10**6>5587*d
    assert r[3:]==(722,21,12,21,1,0) and ll[3:]==(722,21,21,12,0,1)
    assert r[1:3]==ll[1:3]
    assert next(k for k,(x,y) in enumerate(zip(a,b),30) if x!=y)==722
    assert 558648138584906003633*d<r[1]*10**23<=r[2]*10**23<558648138584906003634*d
    print('closed-loop boundary x 10^23',r[1]*10**23//d,-(-r[2]*10**23//d))
    for q,m in [(558648138584906003633,1780),(558648138584906003634,1771)]:
        assert orbit.evaluate(q,10**23,F(4,5))[0]==m
    print('frozen from 5586 at 5587',peak(fa),'actual',peak(mb))
    print('frozen from 5587 at 5586',peak(fb),'actual',peak(ma),
          'commands changed',sum(x!=y for x,y in zip(a,b)))

if __name__=='__main__':
    run()
    boundary()
