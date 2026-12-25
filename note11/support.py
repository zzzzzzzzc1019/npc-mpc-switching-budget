"""Two-weight support. Default: verify the 27 derived rows.
Optional: python -B support.py F01.mat output.csv (trusted private file + scipy).
"""
from pathlib import Path
import csv,sys
from fractions import Fraction as F
from itertools import groupby
from derive import center,step,opts,rotate,A,enclose,S,total,diff,times
if not __debug__: raise RuntimeError('assertions required')
D=10**18
def derive_rows(read,file):
    d=read(file)
    for k in range(30,4000):
        assert d['lambda_v'][k]==.4 and d['lambda_sw'][k]==12761/2**23
        s,t=(A.index(tuple(d[name][k])) for name in ('D2_sold','D2_snext'))
        u,l=F(d['D2_Vup'][k]),F(d['D2_Vdown'][k])
        V=enclose(u+l);e=center(d['D2_eabc'][k]);ne=rotate(e)
        r=rotate(rotate(center(d['iref'][k])))
        x,h=step(center(d['iabc'][k]),enclose(u-l),s,e,V)
        def pack(b):
            den=10000*S//D
            z=b[0]//den
            assert b[1]<=(z+1)*den
            return z
        rows=[]
        for a,m in opts[s]:
            y,z=step(x,h,a,ne,V)
            error=[diff(i,j) for i,j in zip(y,r)]
            rows.append((k,s,t,a,m,pack(total(times(j,j) for j in error)),pack(times(z,z))))
        yield rows

def feasible(constraints,fixed):
    # Require p + v*q + c*U >= 0, U = D*w/6. Eliminate U>=0.
    lo=[(0,0,1)];hi=[];lines=[]
    for p,q,c in constraints:
        if c>0:lo.append((p,q,c))
        if c<0:hi.append((p,q,c))
        if c==0:lines.append((p,q))
    for a,b,c in lo:
        for x,y,z in hi:
            lines.append((c*x-z*a,c*y-z*b))
    if fixed:return all(5*a+2*b>=0 for a,b in lines)
    L=F(0);R=None
    for a,b in lines:
        if b>0:L=max(L,F(-a,b))
        if b<0:R=F(-a,b) if R is None else min(R,F(-a,b))
        if b==0 and a<0:return False
    return R is None or L<=R

def check(rows):
    k,s,t=rows[0][:3]
    assert all(r[:3]==(k,s,t) for r in rows)
    assert [(a,m) for _,_,_,a,m,i,d in rows]==opts[s]
    terms={a:(i,d,m) for _,_,_,a,m,i,d in rows}
    I,H,M=terms[t]
    g={a:5*i+2*d for a,(i,d,m) in terms.items()}
    tol=F(12761,2**23)*5*D
    assert g[t]+7<=min(g.values())+tol
    assert all(g[a]>min(g.values())+7+tol for a,(i,d,m) in terms.items() if m<M)
    assert all(g[a]>g[t]+7 for a,(i,d,m) in terms.items() if m==M and a!=t)
    def test(b,fixed):
        return feasible([(i-I+b,d-H+b,m-M) for a,(i,d,m) in terms.items() if a!=t],fixed)
    answer=[]
    for fixed in [True,False]:
        outer=test(1,fixed)
        # Replace +1 by -2 to require strict superiority despite rounding.
        assert outer==test(-2,fixed),('ambiguous',k)
        answer.append(outer)
    if k in (872,2965):
        aa,bb,new={872:(12,24,25),2965:(15,25,12)}[k]
        i,j,n=terms[aa];l,r,o=terms[bb]
        assert n+o==2*M and M==terms[new][2]==1
        di,dh=i+l+2-2*I,j+r+2-2*H
        assert di<0 and dh<0
        # v=.1, w=.003, so J * (10 D) = 10 I + H + m*D/200
        J={a:10*i+h+m*(D//200) for a,(i,h,m) in terms.items()}
        assert all(J[new]+11<J[a] for a in J if a!=new)
        print('k, target, replacement, rivals, difference bounds',k,t,new,aa,bb,di,dh)
    return tuple(answer)

def extract(read,file,target):
    nfixed=nboth=0
    with target.open('w',newline='',encoding='ascii') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow('k,sold,target,action,m,Ji,Jv'.split(','))
        for rows in derive_rows(read,file):
            fixed,free=check(rows)
            if not fixed:nfixed+=1
            if not free:
                nboth+=1
                wr.writerows(rows)
    print('unsupported among 3970 rows, fixed and free v',nfixed,nboth)

def audit():
    with Path(__file__).with_name('unsupported.csv').open() as f:
        rd=csv.reader(f);next(rd)
        rows=[tuple(map(int,row)) for row in rd]
    keys=[]
    for k,group in groupby(rows,key=lambda r:r[0]):
        assert check(list(group))==(False,False)
        keys.append(k)
    assert 872 in keys and 2965 in keys and len(set(keys))==len(keys)==27
    print('unsupported public rows',len(keys))
if __name__=='__main__':
    if len(sys.argv)>1:
        from scipy.io import loadmat
        extract(lambda p:loadmat(p,simplify_cells=True)['D'],Path(sys.argv[1]),Path(sys.argv[2]))
    else:audit()
