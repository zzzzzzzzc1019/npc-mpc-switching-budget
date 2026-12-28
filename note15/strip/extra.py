"""Check the third plant 0.7034 on the common closed rectangle."""
import sys
from fractions import Fraction as F
if not __debug__: raise SystemExit('Use Python with assertions enabled.')
sys.dont_write_bytecode=True
import active
from active import d, BOX, VL, VH, QL, QH, REFLO, difference, output, val

EXPECTED={
    ((330,23),(1357,7)):(1611,7799379089644,5046715369569,5046715369570),
    ((330,23),(1357,6)):(1607,7799379089644,4940094864821,4940094864822),
    ((330,10),(2671,24)):(1593,7799379089644,5138457235141,5138457235142),
    ((330,10),(2671,21)):(1594,7799379089644,5042123400755,5042123400756)}

def leaves():
    count=[0]
    for u in d.snap['on']:count.append(count[-1]+u)
    initial=30,d.x0,d.h0,d.s0,count,F(d.snap['peak_prior']),0,0,0,[]
    stack=[initial];proof={};coeff={}
    while stack:
        k0,x,h,s,count,peak,M,low,high,path=stack.pop()
        for k in range(k0,4000):
            e,g,r=d.sources()[k-30]
            row=d.cells(x,h,s,e,g,r)
            def dominates(a,b):
                return all((b[2]-a[3])*n+(b[4]-a[5])*v+(b[1]-a[1])*q>0 for n,v,q in BOX)
            a=d.select(row,BOX[0])
            # Every discarded entry scores strictly worse at all four vertices.
            options=[a]+[j for j in row if j[0]!=a[0] and not dominates(a,j)]
            x,h=d.step(x,h,s,e,7034)
            def child(u,steps):
                j,m=u[:2]
                assert m%d.SS==0
                y,f=d.step(x,h,j,g,7034)
                z=max(peak,F(max(map(abs,h+f)),d.S))
                i,t=d.norm(y,r) if k>=2000 else (0,0)
                hist=count.copy() if len(options)>1 else count
                hist.append(hist[-1]+m//d.SS)
                mx=max(M,hist[-1]-hist[-2001]) if k>=1999 else M
                return k+1,x,h,j,hist,z,mx,low+i,high+t,steps
            if len(options)==1:
                _,x,h,s,count,peak,M,low,high,path=child(a,path)
            else:
                assert len(options)==2
                a,b=sorted(options,key=lambda t:t[0])
                assert all(dominates(z,j) for z in options for j in row if j not in options)
                A,B,C=difference(row,a[0],b[0])
                assert (a[0],b[0],C)=={330:(10,23,1),1357:(6,7,-1),2671:(21,24,1)}[k]
                assert k not in coeff
                coeff[k]=((-A[1],-A[0]),(-B[1],-B[0])) if C==1 else (A,B)
                for u in (a,b):
                    stack.append(child(u,path+[(k,u[0])]))
                break
        else:
            assert len(count)==4001
            metrics=M,d.upper(peak),d.scaled(F(low,6000*d.SS)),d.upper(F(high,6000*d.SS))
            key=tuple(path)
            assert key not in proof and M<=1777 and peak<=8
            proof[key]=metrics
            assert metrics==EXPECTED[key]
            if key==((330,10),(2671,24)):assert metrics[2]>REFLO+1
            else:assert metrics[3]<REFLO
            print('path, M Dhi12 Elo12 Ehi12:',key,metrics,flush=True)
    assert proof==EXPECTED
    return coeff

def run():
    U,L=active.run()
    lines=leaves()
    H,J,K=map(lines.__getitem__,(330,1357,2671))
    for t,f in (('H',H),('J',J),('K',K)):
        output(t+' intercept',f[0]);output(t+' slope',f[1])
    # A strictly decreasing affine difference, positive even at the right end.
    assert U[1][0]>H[1][1]
    a,b=val(H,VH);c,l=val(U,VH)
    assert a-l>F('0.00663')
    output('min H-U',(a-l,b-c))
    # Both good continuations occur on the 7013/7041 polygon.
    for v,q in ((F('1.049900'),QL),(VH,F('7392.5'))):
        assert VL<=v<=VH and QL<=q<=QH
        assert val(L,v)[1]<q<val(U,v)[0]<val(H,v)[0]
    assert QL<val(J,F('1.049900'))[0] and F('7392.5')>val(J,VH)[1]
    # An actual counterexample to requiring all of the original rectangle to pass.
    assert val(U,VL)[1]<val(H,VL)[0]<=val(H,VL)[1]<QL<val(K,VL)[0]
    assert QH>val(K,VL)[1]
    print('All points in the joint 7013/7041 polygon pass 7034 strictly.')
    print('At the lower left corner of the surrounding rectangle 7034 fails the MSE test.')
    return H,J,K

if __name__=='__main__':
    run()
