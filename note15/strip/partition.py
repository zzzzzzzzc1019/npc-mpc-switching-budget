"""A third boundary cuts the improving polygon. Exact quantities are defined by pre-switch scores."""
from fractions import Fraction as F
import sys
if not __debug__:raise SystemExit('Use assertions')
sys.dont_write_bytecode=True
import active as a
from active import d,BOX,VL,VH,QL,QH,output,val
def path(action):
    # e4 = 7002. Opposing actions have exactly one opening each.
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for u in d.snap['on']:total.append(total[-1]+u)
    low=high=M=0;peak=F(d.snap['peak_prior'])
    for k,(e,g,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,g,r)
        if k==3221:
            four,sixteen=[next(t for t in row if t[0]==j) for j in (4,16)]
            assert four[1]==sixteen[1]==d.SS
            # 600*(J4-J16) = c - b*v. e4 fixed, common prefix fixed.
            cl,cu=four[2]-sixteen[3],four[3]-sixteen[2]
            bl,bu=sixteen[4]-four[5],sixteen[5]-four[4]
            assert 0<cl<=cu and 0<bl<=bu
            cut=F(cl,bu),F(cu,bl)
            assert VL<cut[0]<=cut[1]<VH
            chosen=four if action==4 else sixteen
        else:
            chosen=d.select(row,BOX[0])
        win,m,_,I,_,Z=chosen
        for j,u,L,_,W,_ in row:
            if j==win or (k==3221 and j in (4,16)):continue
            assert all((L-I)*n+(W-Z)*v+(u-m)*q>0 for n,v,q in BOX),(action,k,j)
        total.append(total[-1]+m//d.SS)
        if k>=1999:M=max(M,total[-1]-total[-2001])
        x,h=d.step(x,h,s,e,7002);s=win
        y,f=d.step(x,h,s,g,7002)
        peak=max(peak,F(max(map(abs,h+f)),d.S))
        if k>=2000:
            l,t=d.norm(y,r);low+=l;high+=t
    assert len(total)==4001 and M<=1777 and peak<=8
    z=d.scaled(F(low,6000*d.SS)),d.upper(F(high,6000*d.SS))
    assert z==((5121438883740,5121438883741) if action==4 else (5071158440943,5071158440944))
    print(7002,action,M,d.upper(peak),z)
    return cut
def run():
    guard=path(16)
    assert path(4)==guard
    output('critical v',guard,26)
    # One orbit supplies a matching lower bound over the rectangle.
    ref,cmd=d.replay(1049945,7392,7052,[(v,q) for v in (VL,VH) for q in (QL,QH)],trace=True)
    assert len(cmd)==3970 and ref[3:5]==[5120208054779,5120208054780] and ref[-1]>0
    print(7052,ref)
    u,l=a.run()
    assert a.atq(l,QL)[1]<guard[0]
    assert val(u,guard[0])[0]>F('7392.5') and val(u,guard[1])[1]<F('7392.6')
    output('open upper q projection',(val(u,guard[0])[0],val(u,guard[1])[1]),14)
    for v in range(1049900,1049971):
        t=F(v,10**6)
        assert val(l,t)[1]<QL<val(u,t)[0] and t<guard[0]
    return guard
if __name__=='__main__':run()
