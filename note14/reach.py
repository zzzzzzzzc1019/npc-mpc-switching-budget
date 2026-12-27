"""For the successful 9300 feedback trace, can each action be priced?
A support test at .8 followed by elimination over the nonnegative quadrant.
"""
from variable import envelope
from race import *
def replay(e):
    x,h,s=X,H,A
    ell=F(e,10);u=1
    n1=n2=unknown=0
    earliest=None
    for k,(now,ne,r,_) in enumerate(sources(),30):
        px,ph=advance(x,h,s,now)
        x,h=plant(x,h,s,now,ell)
        u=grow(u);b=grow(u)
        assert 10*b<D
        err=5000000*b*D
        tol=2*600*100*err
        score=[];raw={}
        for j,m in allow[s]:
            ii,d=advance(px,ph,j,ne)
            a=[i-z for i,z in zip(ii,r)]
            assert max(map(abs,a+[d]))<100000*D
            i=sum(t*t for t in a);y=d*d
            score.append((600*(100*i+80*y),j,m))
            raw[j]=(m,i,y)
        old=s
        s,m,val=pick(score,'E',9300,100*D*D,tol)
        if (e,k)==(900,65):
            assert (old,s,m)==(23,20,1)
            assert raw[11][0]+raw[23][0]==2*m
            for col in [1,2]:
                assert 2*raw[20][col]-raw[11][col]-raw[23][col]>4*err
            for j in (11,20,23):
                a,i,y=raw[j]
                print('example',j,a,i/D**2,y/D**2,
                      (600*(100*i+80*y)-min(score)[0])/(100*D**2))
        if not m:continue
        l=max([0]+[(val-z)*(6//(j-m)) for z,t,j in score if j>m])
        hq=min((z-val)*(6//(m-j)) for z,t,j in score if j<m)
        if hq>l+12*tol:continue
        if hq>=l-12*tol:
            unknown+=1;continue
        n1+=1
        def low(t):
            z=(t-err)*10**12//D**2
            assert (t+err)*10**12//D**2==z
            return z
        book={j:(a,low(i),low(y)) for j,(a,i,y) in raw.items()}
        if envelope(book,s,True):continue
        if envelope(book,s,False):
            unknown+=1;continue
        n2+=1
        if earliest is None:earliest=(k,old,s,m)
    return (e,n1,n2,unknown,*(earliest or (-1,)*4))
def audit():
    vals=[replay(e) for e in gsets['62']]
    assert len(vals)==62 and all(0<r[2]<=r[1] and r[3]==0 for r in vals)
    assert sum(r[1] for r in vals)==7383 and sum(r[2] for r in vals)==1654
    for j in [1,2,3]:
        print('column',j,'sum',sum(r[j] for r in vals),'min,max',
              min((r[j],r[0]) for r in vals),max((r[j],r[0]) for r in vals))
    print('positive sites',sum(r[1]>0 for r in vals),sum(r[2]>0 for r in vals))
    print('first joint exception',min((r[4],r[0],*r[5:]) for r in vals if r[2]))
    print('at ell=1.292',vals[-1])
    print('at ell=1.300',vals[-2])
if __name__=='__main__':audit()
