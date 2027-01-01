from tree import Fr, time, math, kids, DD, D, R, Q, past, x0
from collections import deque
def audit_long(rad,H=4000,cap=1000000,sleep=1.1):
    rho=int(Fr(rad)*DD)
    todo=[(0,x0,15,deque(past),sum(past),deque(),0,0,0,0,0,0,0,0,0,0,0,())]
    start=tick=time.perf_counter();nodes=0;leaves=[];splits=0
    while todo:
        k,x,j,mq,m,eq,lo,hi,mpeak,active,dpeak,wl,wh,wk,rl,ru,n,b=todo.pop()
        while k<H:
            nodes+=1
            if nodes>cap:print('cap',H,rad,nodes,len(leaves),k);return
            if sleep and nodes%1800==0:
                time.sleep(sleep*(time.perf_counter()-tick));tick=time.perf_counter()
                if nodes%540000==0:print('prog',rad,nodes,round(time.perf_counter()-start))
            ks=kids(x,j,k,rho)
            if len(ks)>1:splits+=1
            for p in range(len(ks)-1,-1,-1):
                g0,g1,i,mt,y,c,e=ks[p]
                mc=mq.copy() if p else mq
                ec=eq.copy() if p else eq
                mc.append(mt);ma=m+mt
                el=lo+c;eh=hi+e
                ec.append((c,e))
                if len(ec)>2000:
                    u,vv=ec.popleft();el-=u;eh-=vv
                mb=max(mpeak,ma);ac=max(active,ma) if k>=1999 else active
                ma-=mc.popleft()
                d=max(dpeak,abs(y[2]))
                lp=max(wl,el) if k>=1999 else wl;hp=max(wh,eh) if k>=1999 else wh
                wi=k if k>=1999 and eh>wh else wk
                if p:
                    todo.append((k+1,y,i,mc,ma,ec,el,eh,mb,ac,d,lp,hp,wi,max(rl,g0),max(ru,g1),n+1,b+((k,i),)))
                else:
                    k+=1;x=y;j=i;m=ma;lo=el;hi=eh;mpeak=mb;active=ac;dpeak=d;wl=lp;wh=hp;wk=wi
        leaves.append((rl,ru,mpeak,active,dpeak,wl,wh,wk,n,b))
    print('end',H,rad,nodes,len(leaves),splits,round(time.perf_counter()-start,1))
    for v in ('0','.01','.02','.03','.04','.05','.06','.07','.08','.09','.10'):
        if Fr(v)>Fr(rad):break
        sub=[a for a in leaves if a[0]<=DD*Fr(v)]
        assert all(a[1]<=DD*Fr(v)for a in sub)
        bad=[a for a in sub if a[2]>1777 or a[4]+R>8*Q or a[6]*625>6000*1296*D]
        assert all(a[2]>1777 or a[4]-R>8*Q or a[5]*625>6000*1296*D for a in bad)
        print('L',v,len(sub),len(bad),max(a[2]for a in sub),max(a[3]for a in sub),(max(a[4] for a in sub)+R)/Q,math.sqrt(max(a[6]for a in sub)/6000/D))
    if bad:
        r=min(bad)
        print('first',r[0]/DD,r[1]/DD,r[2:4],r[4]/Q,math.sqrt(r[5]/6000/D),r[7:])
    return leaves
s=audit_long('.08',cap=7020000,sleep=0)

assert s is not None and len(s)==10988 and all(a[2]<=1777 and a[4]+R<=8*Q and a[6]*625<=6000*1296*D for a in s)
