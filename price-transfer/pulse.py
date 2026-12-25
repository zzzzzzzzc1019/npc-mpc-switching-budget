"""One-command interventions. No clipping before or after the intervention.
Benchmarks on the public Note 6 seed. Run Python 3.10+ without -O.
"""
from verify import *
from note6.verify import read
from collections import deque

"""Cross-check all nominal intervention command words using the integer
centres and error radii from Note 11's independent kernel."""
from note11 import orbit as O

def check_word(w,at,seq):
    # Outside the one branch both programs MUST choose the same unique W
    # command. At the branch an ID is imposed. Its expressibility and
    # admissible parameters are verified separately by the interval code.
    x,h,a=O.X,O.H,O.A
    hist=O.ON[:];price=int(w*10**12)
    assert F(price,10**12)==w
    unit=5*O.D**2*10000//10**12
    for k,(e,g,r,b) in enumerate(O.sources(),start=30):
        x,h=O.advance(x,h,a,e)
        rows=[]
        for t,m in O.allow[a]:
            i,d=O.advance(x,h,t,g)
            dif=[s-z for s,z in zip(i,r)]
            assert max(map(abs,dif+[d]))<10**5*O.D and 10*b<O.D
            rows.append((6*(5*sum(z*z for z in dif)+2*d*d),m,t))
        if k!=at:
            m,t,_=O.win(rows,price*unit,6*5*5*10**6*b*O.D)
            assert t==seq[k-30]
        else:
            t=seq[k-30]
            m=next(m for _,m,z in rows if z==t)
        hist.append(m);a=t
    assert len(hist)==4000
    return O.peak(hist)


def replay(v,w,k0,mode,arg=F(0),radius=F(0),weight_radius=F(0)):
    # For a fixed command history, guard every possible W weight in a box.
    # radius applies to v, weight_radius applies to w outside k0.
    i,d,s,e,r,V,history,prior=read()
    x=step(i,d,s,e,V)
    e=rotate(e);r=rotate(rotate(r))
    q=deque(history);balance=sum(q)
    peak=0;D=max(prior,mag(x[1]));lower=0;ss=[];path=[];initial=None
    for k in range(30,4000):
        R=row(x,s,e,r,V)
        fs={a:score(y,v) for a,y in R.items()}
        def W(a):return fs[a][1]+R[a][2]*w*U/6
        t=min(R,key=W)
        assert strict(R,t,'W',v,w)
        if k==k0:
            initial=(R,t)
            if mode=='E':
                t=arg[0]
                ev=arg[2] if len(arg)==3 else v
                assert strict(R,t,'E',ev,arg[1])
            elif mode=='W':
                t=arg[0]
                assert strict(R,t,'W',v,arg[1])
            elif mode=='force':
                t=arg
                assert t in R
            else:assert mode=='base'
        if (radius or weight_radius) and (k!=k0 or mode=='base'):
            for z in R:
                if z==t:continue
                a=R[t][2];b=R[z][2]
                d0=R[z][1][0]-R[t][1][1]
                d1=R[z][1][1]-R[t][1][0]
                dmax=max(abs(d0),abs(d1))
                assert 6*(fs[z][0]-fs[t][1]-radius*dmax)+U*((b-a)*w-abs(b-a)*weight_radius)>0,(k,z,t)
        I,_,m,x=R[t];s=t
        path.append(t);ss.append(I)
        D=max(D,mag(x[1]));lower=max(lower,x[1][0],-x[1][1])
        q.append(m);balance+=m
        if len(q)==2000:
            peak=max(peak,balance)
            balance-=q.popleft()
        e=rotate(e);r=rotate(r)
    assert D<=8*S or lower>8*S
    assert initial is not None
    assert check_word(w,k0,path)==peak
    final=total(ss[-2000:]);all_sse=total(ss)
    print(k0,mode,path[k0-30],peak,'D up',float(F(D,S)),
          'ok',D<=8*S and peak<=1777,
          'last',show_rms(scale(final,1,1000)),
          'all',show_rms(scale(all_sse,2,len(ss))),flush=True)
    return initial,peak,D,final,all_sse,path,lower

def allowed(row):
    return tuple([t for t in row if outer([(row,t)],kind)] for kind in ('W','E'))

def check():
    v=F('.4')
    w1,w2=map(F,['.004819467198','.004780821655'])
    def run(w,j,mode='base',arg=()):
        return replay(v,w,j,mode,arg,F('1e-6'),F('1e-9'))
    base=run(w2,184)
    row,target=base[0]
    assert len(row)==18
    assert target==20 and allowed(row)==([10,20],[10,19,20])
    assert all(row[j][2]==m for j,m in [(10,0),(19,1),(20,2)])
    # A short certificate independent of the interval elimination code.
    for ix in (0,1):
        err=3*row[10][ix][1]+row[20][ix][1]-4*row[19][ix][0]
        print('coefficient upper',ix,err/U)
        assert err<0
    for a in row:
        if a in (10,19,20):continue
        assert any(row[t][2]<=row[a][2] and all(row[t][ix][1]<row[a][ix][0]
                   for ix in (0,1)) for t in (10,20)),a
    # Tight all-weight action regret (not a current RMSE).
    # All other rivals were dominated. At the crossing of 10 and 20
    # with w=0, the dual lower bound from their mixture is attained.
    def frac(z):
        return F(z[0],U),F(z[1],U)
    def sub(a,b):
        return a[0]-b[1],a[1]-b[0]
    i,j,k=[frac(row[t][0]) for t in (10,19,20)]
    d,h,z=[frac(row[t][1]) for t in (10,19,20)]
    a,b,c=sub(i,k),sub(z,d),sub(h,d)
    assert min(a[0],b[0],c[0])>0
    v0=(a[0]/b[1],a[1]/b[0])
    alpha=(c[0]/b[1],c[1]/b[0])
    assert 0<alpha[0]<=alpha[1]<F(1,2)
    left,right=sub(j,i)
    regret=(left+alpha[0]*a[0],right+alpha[1]*a[1])
    assert F('0.0002875652765748')<regret[0]<=regret[1]<F('0.0002875652765749')
    print('crossing v, mixture coefficient, minimum regret (rounded)',
          float(v0[0]),float(alpha[0]),float(regret[0]))
    for ev in (v-F('1e-6'),v+F('1e-6')):
        for eps in [F('.0018'),F('.0021')]:
            assert strict(row,19,'E',ev,eps)
    # Certify the whole rectangle, including potential changes in the
    # identity of the group minimum. Here ID 20 stays the global minimum.
    for ev in (v-F('1e-6'),v+F('1e-6')):
        assert strict(row,20,'W',ev,F(0))
    a=run(w2,184,'W',(10,F('.05')))
    b=run(w2,184,'E',(19,F('.0019')))
    assert a[6]>F("8.06014")*S and b[2]<F("7.79938")*S
    assert base[1]==1787 and a[1]==1771 and a[6]>8*S
    assert b[1]==1777 and b[2]<8*S
    assert b[3][1]<base[3][0] and b[4][0]>base[4][1]
    shared=None
    for w in (w1,w2):
        b=run(w,69)
        R,t=b[0]
        if shared is not None:assert shared==(b[5][:39],R)
        shared=(b[5][:39],R)
        assert t==11 and allowed(R)==([11,23],[11,14,20,23])
        assert b[1]>1777 or b[6]>8*S
        for ix in (0,1):
            assert R[11][ix][1]+R[23][ix][1]<2*R[20][ix][0]
        stay=run(w,69,'W',(23,F('.05')))
        save=run(w,69,'E',(20,F('.0034')))
        alt=run(w,69,'E',(14,F('.0031'),F('.8')))
        assert max(stay[1],save[1])<=1777 and max(stay[2],save[2])<=8*S
        assert alt[1]>1777 or alt[6]>8*S
        if w==w1:assert save[3][1]<stay[3][0]
        else:assert save[3][0]>stay[3][1]
    print('PASS')

if __name__=='__main__':check()
