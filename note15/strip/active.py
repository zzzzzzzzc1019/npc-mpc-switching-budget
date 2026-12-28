"""Strict threshold certificate for two plants on a closed weight rectangle.
Run python -B active.py with ../confirm/dualcheck.py and note6/seed.json.
The two forced continuations are checked even outside their true selection cells.
"""
from pathlib import Path
import sys
from fractions import Fraction as F
if not __debug__: raise SystemExit('Use Python with assertions enabled.')
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'confirm'))
import dualcheck as d

VL,VH,QL,QH=F('1.049899'),F('1.05'),F(7392),F('7392.705')
BOX=[d.ints(v,q) for v,q in ((VL,QL),(VH,QL),(VH,QH),(VL,QH))]
RULES=[(7013,1347,4,17),(7041,2427,10,19)]
REFLO=5131853413635
EXPECTED={
    (7013,4):(1614,7799379089644,5114376156924,5114376156925),
    (7013,17):(1624,7799379089644,5143273368626,5143273368627),
    (7041,10):(1603,7799379089644,5038923360641,5038923360642),
    (7041,19):(1615,7799379089644,5189054466522,5189054466523)}

def difference(row,win,lose):
    # Difference of rival minus preferred, in 600*score units.
    a,b=[next(z for z in row if z[0]==which) for which in (win,lose)]
    assert win<lose and abs(b[1]-a[1])==d.SS
    return ((F(b[2]-a[3],d.SS),F(b[3]-a[2],d.SS)),
            (F(b[4]-a[5],d.SS),F(b[5]-a[4],d.SS)),(b[1]-a[1])//d.SS)

def play(e4,k0,win,lose,take):
    x,h,s=d.x0,d.h0,d.s0
    assert take in (win,lose) and len(d.snap['on'])==30
    count=[0]
    for n in d.snap['on']:count.append(count[-1]+n)
    peak=F(d.snap['peak_prior']);M=low=high=0;gap=10**30
    for k,(e,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,g,r)
        if k==k0:
            coeff=difference(row,win,lose)
            t=next(z for z in row if z[0]==take)
        else:t=d.select(row,BOX[0])
        a,m,_,I,_,Z=t
        for j,u,L,_,W,_ in row:
            if j==a or (k==k0 and j in (win,lose)):continue
            for n,v,q in BOX:
                # Compare candidate j's lower score with a's upper one.
                margin=(L-I)*n+(W-Z)*v+(u-m)*q
                assert margin>0,(e4,k0,take,k,a,j)
                if margin*10**12<gap*(n*600*d.SS):
                    gap=margin*10**12//(n*600*d.SS)
        x,h=d.step(x,h,s,e,e4);s=a
        y,f=d.step(x,h,s,g,e4)
        peak=max(peak,F(max(map(abs,h+f)),d.S))
        if k>=2000:
            l,u=d.norm(y,r);low+=l;high+=u
        assert m%d.SS==0
        count.append(count[-1]+m//d.SS)
        if k>=1999:M=max(M,count[-1]-count[-2001])
    assert len(count)==4001 and gap>0
    metrics=M,d.upper(peak),d.scaled(F(low,6000*d.SS)),d.upper(F(high,6000*d.SS))
    assert metrics==EXPECTED[e4,take]
    assert M<=1777 and peak<=8
    assert (metrics[3]<REFLO if take==win else metrics[2]>REFLO+1)
    print('e4 k id M Dhi12 Elo12 Ehi12 strict-gap12:',e4,k0,take,*metrics,gap,flush=True)
    return coeff

def output(name,bounds,digits=15):
    n=10**digits
    l,r=bounds
    assert l<=r
    a=l*n//1;b=-(-r*n//1)
    assert b-a<=1
    def fmt(z):
        return ('-' if z<0 else '')+str(abs(z)//n)+'.'+str(abs(z)%n).zfill(digits)
    print(name,'['+fmt(a)+', '+fmt(b)+']')

def val(line,v):
    a,b=line
    return a[0]+b[0]*v,a[1]+b[1]*v

def atq(line,q):
    a,b=line
    assert q>a[1] and b[0]>0
    return (q-a[1])/b[1],(q-a[0])/b[0]

def geometry(up,down):
    # U=A+Bv and L=C+Dv. For both good actions, require L<=q<=U.
    a,b,c=up;x,y,z=down
    assert (c,z)==(-1,1)
    U=a,b;L=(-x[1],-x[0]),(-y[1],-y[0])
    for name,t in zip(('U intercept','U slope','L intercept','L slope'),(*U,*L)):output(name,t)
    assert U[1][0]>L[1][1]>0
    assert val(U,VL)[0]>val(L,VL)[1]
    assert val(U,VL)[1]<QL<val(L,VH)[0]<val(U,VH)[0]
    assert val(U,VH)[1]<QH<QL+1 and QL.denominator==1
    l=atq(U,QL);r=atq(L,QL)
    assert VL<l[0]<=l[1]<r[0]<=r[1]<VH
    for name,t in [('U^-1(7392)',l),('L^-1(7392)',r),('L(1.05)',val(L,VH)),('U(1.05)',val(U,VH))]:
        output(name,t)
    lo,hi=1049900,1049970
    assert lo-1<10**6*l[0]<=10**6*l[1]<lo
    assert hi<10**6*r[0]<=10**6*r[1]<hi+1
    print('common integer pairs at q=7392:',lo,'through',hi,'count',hi-lo+1)
    return U,L

def run():
    # Identification of this value with the global F(B) uses the confirm check.
    b,_=d.replay(1050000,7423,7048)
    assert b[3:5]==[REFLO,REFLO+1]
    lines=[]
    for rule in RULES:
        preferred,other=(play(*rule,a) for a in rule[-2:])
        assert preferred==other
        lines.append(preferred)
    return geometry(*lines)

if __name__=='__main__':
    run()
