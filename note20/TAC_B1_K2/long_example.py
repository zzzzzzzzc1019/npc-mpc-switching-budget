from tree import Fr, time, math, kids, DD, D, R, Q, past, x0
from collections import deque
def extend(tag,maxh,seq,H=4000):
    rho=int(Fr(maxh)*DD);x=x0;j=15;mq=deque(past);m=sum(past);mb=0;full=0;d=0;energy=0;ec=deque();pk=0;firstfail=None;imax=0
    for k in range(H):
        ks=kids(x,j,k,rho)
        i=(fork.get(k,ks[0][2])!=ks[0][2])
        gl,gu,j,me,x,l,u=ks[-int(i)]
        assert j==fork.get(k,j)
        if i:print(k,end=' ')
        energy+=u;ec.append(u)
        if len(ec)>2000:energy-=ec.popleft()
        m+=me;mb=max(mb,m)
        if k>=1999:
            if energy>pk:pk=energy;imax=k
            full=max(full,m)
        mq.append(me);m-=mq.popleft();d=max(d,abs(x[2])+R)
        if firstfail==None and (pk*625>6000*1296*D or d>8*Q or mb>1777):firstfail=k
        if k+1 in (2000,4000):
            print(tag,k+1,full,mb,d/Q,math.sqrt(pk/D/6000),imax,firstfail)
fork=dict([(251, 25), (774, 7), (1200, 11), (1397, 14), (1598, 20), (1600, 22), (1728, 18), (1787, 22), (2055, 21), (2568, 7), (2647, 7), (2743, 8), (2852, 4), (2899, 17), (2933, 8), (2998, 5), (3053, 14), (3076, 5), (3153, 5), (3412, 23), (3519, 19), (3598, 20)])
extend('check','.10',lambda x:True)
