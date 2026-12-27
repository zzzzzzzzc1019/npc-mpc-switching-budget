"""Exact checks for two constructed D2 one-decision examples.
No MATLAB or experimental inputs. Python 3.10+, with integer Fractions.
"""
from fractions import Fraction as Q
if not __debug__:raise RuntimeError('Assertions must remain enabled.')
g=Q(1,1378)
R=Q(1,10)
v=Q(9,10)
q=7054
V=18000
def scale(a,y):return tuple(a*t for t in y)
def sub(y,z):return tuple(a-b for a,b in zip(y,z))
def dot(y,z):return sum(a*b for a,b in zip(y,z))
def n2(y):return dot(y,y)
def shift(t,d):
    poles=[Q(V*a+abs(a)*d,2) for a in t]
    return tuple(-g*(p-sum(poles)/3) for p in poles)
def action(j):
    return tuple((j//i)%3-1 for i in [9,3,1])
def count(t):return sum(map(abs,t))
def midpoint(t,I):return -sum((u for u,a in zip(I,t) if not a),Q(0))/44
def polynomials(d,I,e,h):
    # Coefficients of the unnormalized score gap to action 13.
    # x = 1/ell - 1/ell_c. I is the predicted latched-step current at x=0.
    assert sum(I)==sum(e)==sum(h)==0
    gaps=[]
    for j in range(27):
        t=action(j);w=shift(t,d)
        dc=d+midpoint(t,I)
        rate=midpoint(t,scale(g,e))
        a=n2(w)-2*dot(h,w)+v*(dc**2-d**2)+Q(q*count(t),600)
        b=2*(1-R*g)*g*dot(e,w)+2*v*dc*rate
        c=v*rate**2
        gaps.append((a,b,c))
    return gaps
def actual(e,I,h):
    # One fixed zero warm-up before decision 0. Predictor uses nominal g TWICE.
    # J denotes common initial current, P rotation satisfies ||P-Id||<.004.
    a=1-R*g;dz=Q(2,10**6);zm=1+dz
    assert n2(e)<11000**2 and n2(I)<13**2 and n2(h)<6**2
    assert a-R*g>0 and (13+g*11000*(zm+1/a))/(a-R*g)<31
    assert 31+g*zm*11000/a<40 and g*11000/a<8
    assert (1/a-1)*11000+R*31<4
    assert 4+Q(4,1000)*11000<50 and 4+Q(8,1000)*11000<95
    # X is the true current at time 1. U bounds ||X-I||.
    U=g*dz*(11000+11050+R*40)
    assert 2*U/44<Q(1,1000)
    # H is true current error after 0,0. A bounds ||H+h||.
    A=U+g*dz*(11095+R*13)
    # ||X'-2ge|| <= V1.  ||H'-3ge|| <= B.
    V1=g*(50+R*40)+g*dz*R*8
    B=V1+R*g*zm*(2*g*11000)+R*g*U+g*(95+R*13)
    assert A<Q(1,10000) and B<Q(13,100)
    assert -3*g*dot(h,e)+6*B+A*(3*g*11000+B)<0
    return A,B
def isolate():
    d=Q(79,10);I=(Q(44,5),0,-Q(44,5));e=(2000,5800,-7800)
    C=Q(3000001,3000000);zc=1/C
    D=Q(1,10**6);X=2*D
    assert 1-D<C<1+D and (C-1+D)/(2*D)==Q(2,3)
    assert abs(1/(1-D)-zc)<X and abs(1/(1+D)-zc)<X
    assert all(abs(1/(1+t)-1)<X for t in (D,-D))
    pre=polynomials(d,I,e,(0,0,0))
    ha=pre[4][0]/(g*(V-d));hc=-pre[14][0]/(g*(V+d))
    h=(ha,-ha-hc,hc)
    p=polynomials(d,I,e,h)
    assert p[13]==(0,0,0)
    for j in range(27):
        a,b,c=p[j]
        if j not in [4,13,14]:assert a-abs(b)*X-abs(c)*X**2>1
        if j!=13:assert a+Q(count(action(j)),600)-abs(b)*X-abs(c)*X**2>0
    _,b,c=p[4];_,d1,f=p[14]
    assert p[4][0]==p[14][0]==0
    assert b-X*abs(c)>0 and d1-b>X*abs(f-c)
    assert d+midpoint(action(4),I)==Q(81,10)
    assert d+midpoint(action(14),I)==Q(77,10)
    # Compare actual measurements with D_t(I), using the U bound in actual().
    assert Q(81,10)-Q(1,1000)>8 and Q(77,10)+Q(1,1000)<8
    assert X*abs(midpoint(action(14),scale(g,e)))<Q(1,100)
    A,B=actual(e,I,h)
    w=shift(action(14),d)
    assert n2(w)<6**2 and n2(sub(w,h))<n2(h)-8
    A14=A+6*X
    assert 8>2*12*A14+A14**2+2*6*A+A**2
    print('isolated: h',list(map(float,h)),'slopes',float(b),float(d1),'tracking gap',float(n2(h)-n2(sub(w,h))))
    print('min rival at center',float(min(p[j][0] for j in range(27) if j not in (4,13,14))))
    # Strict pocket by a tiny change in the (fixed) reference.
    cap=Q(1,10**6)
    perturb=scale(cap/(g*(V-d)),(1,-1,0))
    assert n2(perturb)<Q(1,10**12)
    h2=sub(h,scale(-1,perturb))
    p2=polynomials(d,I,e,h2)
    assert p2[4]==(-cap,b,c) and p2[14]==p[14]
    # Affine interpolation in mu covers all 0<=mu<=cap.
    for hh,poly in ((h,p),(h2,p2)):
        assert n2(hh)<6**2 and n2(sub(w,hh))<n2(hh)-8
        assert actual(e,I,hh)==(A,B)
        for j in range(27):
            aa,bb,cc=poly[j]
            if j not in [4,13,14]:assert aa-abs(bb)*X-abs(cc)*X**2>1
            if j!=13:assert aa+Q(count(action(j)),600)-abs(bb)*X-abs(cc)*X**2>0
    for t in (-X,X):
        assert 19<b+2*c*t<20
        assert 52<d1-b+2*(f-c)*t<54
        assert Q(81,10)+midpoint(action(4),scale(g,e))*t>8
        assert Q(77,10)+midpoint(action(14),scale(g,e))*t<8
    assert 1/(1-D)-zc>cap/19 and zc-1/(1+D)>cap/19
    assert (1+D)**2<2 and cap/19<D/3
    print('pocket: uniform slope and separation inequalities verified')
def limit():
    u=(Q(1),Q(-1,2),Q(-1,2))
    a=Q(816497,100)*g
    D=6000*g
    eta=Q(1,10**6)
    d=(Q(3,2)*D**2+v*(a/44)**2+Q(q,600))/(3*D)
    p=polynomials(Q(0),scale(a,u),scale(a/g,u),scale(d,u))
    assert p[13]==(0,0,0)
    for j,(A,B,C) in enumerate(p):
        if j not in [4,13]:assert A-abs(B)*eta-abs(C)*eta**2>1
        if j!=13:assert A+Q(count(action(j)),600)-abs(B)*eta-abs(C)*eta**2>0
    assert p[4][0]==0 and p[4][1]>2*abs(p[4][2])*eta
    assert a/44+Q(1,1000)<1
    A,_=actual(scale(a/g,u),scale(a,u),scale(d,u))
    w=shift(action(4),Q(0))
    assert n2(w)<6**2 and n2(sub(w,scale(d,u)))+8<n2(scale(d,u))
    assert 8>2*12*(A+6*eta)+(A+6*eta)**2
    print('unattained: d',float(d),'MSE supremum',float(d*d/2),'tie MSE',float((D-d)**2/2))
if __name__=='__main__':
    isolate()
    limit()
