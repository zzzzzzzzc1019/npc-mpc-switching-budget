"""Realized L differs from predictor after the cut. First closed-loop violation or finite pass.
No future data; one test of the limits of the local implication, not full-order hardware.
"""
from verify import *
def run(ratio,schedule,universal=False,spread=F(0)):
    assert 0<=spread<ratio
    gain=enclose(1/(ratio+spread))[0],enclose(1/(ratio-spread))[1]
    i,d,s,e,r,V,m,peak=read()
    for j in range(30,4000):
        ne=rotate(e);r=rotate(r);ref=rotate(r)
        u,y=step(i,d,s,e,V)
        if j==30:peak=max(peak,mag(y))
        W={}
        for t,n in opts[s]:
            pred,h=step(u,y,t,ne,V)
            err=[diff(a,b) for a,b in zip(pred,ref)]
            term=scale(times(h,h),2,5)
            if universal:
                term=add(times((39999*S//100000,40001*S//100000),times(h,h)),(-S//10000,S//10000))
            g=add(total(times(a,a) for a in err),term)
            W[t]=n,g[0],g[1]
        eps=schedule(j)
        assert F('.001522')<=eps<=F('.001524')
        x=eps*10000*S
        if universal:assert eps==F('.001524')
        L=min(b[1] for b in W.values());U=min(b[2] for b in W.values())
        lower=F('0.001522')*10000*S if universal else x
        possible=[(b[0],b[2],t) for t,b in W.items() if b[2]<=L+lower]
        assert possible,('no choice',j)
        n,score,t=min(possible)
        assert all(a[1]>U+x for a in W.values() if a[0]<n),('cheaper',j)
        assert all(score<a[1] for k,a in W.items() if a[0]==n and k!=t),('tie',j)
        # Physical current increment = nominal increment / ratio. Avoid interval subtraction of
        # nearly identical states by recovering the voltage equation directly.
        pole=[(scale(diff(d,V),1,2),(0,0),scale(add(V,d),1,2))[p+1] for p in A[s]]
        mean=scale(total(pole),1,3)
        i=[add(a,times(scale(diff(diff(g,scale(a,1,10)),diff(b,mean)),1,1378),gain)) for a,g,b in zip(i,e,pole)]
        d=y;s=t;e=ne;m.append(n)
        _,h=step(i,d,s,e,V)
        peak=max(peak,mag(h))
        if max(h[0],-h[1])>8*S:
            return 'D fail',j,float(F(max(h[0],-h[1]),S))
        assert mag(h)<=8*S
        if len(m)>=2000 and sum(m[-2000:])>1777:return 'M fail',j,sum(m[-2000:])
    return 'pass',float(F(peak,S)),max(sum(m[t:t+2000]) for t in range(2001))
if __name__=='__main__':
    lo=F('.001522');hi=F('.001524')
    for a in ['0.7','0.9999','1','1.0001','1.3']:
        print('L/Lnom',a,run(F(a),lambda j:hi),flush=True)
    for a,width,j,minval in [('0.7','1e-7',824,8.49391),('1.0001','1e-8',1129,8.02567)]:
        for rad in [F(0),F(width)]:
            result=run(F(a),lambda k:hi,True,rad)
            assert result[:2]==('D fail',j) and result[2]>minval
            print('all choices',a,'radius',rad,result)
    for lag in [-1,0,1]:
        print('step at',3288+lag,run(F(1),lambda j:hi if j>=3288+lag else lo),flush=True)
    print('ramp',run(F(1),lambda j:lo+(hi-lo)*min(j-30,3900)/3900),flush=True)
    print('accumulated microsteps',run(F(1),lambda j:lo+F(min((j-30)//32, 120),100000000)),flush=True)
