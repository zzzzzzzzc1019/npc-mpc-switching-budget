"""A new inductance interval reverses the finite optimum without breaking a hard constraint."""
from tables import root
from tube import forced,bracket,Q,F,ceil
from verify import read,step,rotate,enclose,mag,diff,S
from cross12 import repeat
if not __debug__:raise RuntimeError("Assertions required")
centre=F(704768,1000000)
def certificate(q):
    g,k,_,ms=forced(105,q,centre*10000,q,3999,False,require_pass=True)
    acts={u:t for *_,u,t,j in g if t>=0}
    assert k==3999 and len(acts)==3970
    h1=bracket(g,1)[0];h2=bracket(g,-1)[0]
    x,d,s,e,r,V,_,_=read()
    gain=enclose(1/centre)
    L=0
    for k in range(30,4001):
        y,d=step(x,d,s,e,V,gain)
        L=ceil(1000005*L,1000000)+sum(mag(diff(a,b)) for a,b in zip(y,x))
        x=y
        e=rotate(e)
        if k<4000:s=acts[k]
    M,D,lo,hi=repeat(105,q,100*centre)
    prefix=[0]
    for m in ms:prefix.append(prefix[-1]+m)
    assert M==max(prefix[w+2000]-prefix[w] for w in range(2001))<=1777
    assert D<8 and lo+1==hi
    print('code',q,'maxM',M,'D',D,'e12',lo,hi,'L <=',ceil(L,S),'theta ticks',h1,h2)
    return (h1,h2,F(L,S),F(lo,10**12),F(hi,10**12))
def main():
    from tiers import report
    (record,)=report(6001,1,0,2)
    assert record[6]=='105/7423' and record[10]=='105/7339'
    assert 226**2*10**8<record[8]-1 and record[8]<228**2*10**8
    a=certificate(7423)
    b=certificate(7339)
    # Inner interval on which the former best exceeds 2.28 A and
    # the former runner-up stays below 2.26 A. Strict rational bounds.
    def holds(t):
        z=F(t,Q)
        return (F(228,100)+a[2]*z)**2<a[3] and (F(226,100)-b[2]*z)>0 and (F(226,100)-b[2]*z)**2>b[4]
    l=0;h=min(a[0],a[1],b[0],b[1])+1
    while h-l>1:
        m=(h+l)//2
        if holds(m):l=m
        else:h=m
    assert l>0 and holds(l)
    lo=centre/(1+F(l,Q));hi=centre/(1-F(l,Q))
    assert F(7047,10000)<lo<centre<hi<F(7048,10000)
    assert lo<=F(704767806244,10**12)<F(704768193756,10**12)<=hi
    print('theta radius',l,'inward at 1e-12',-((-lo*10**12)//1),(hi*10**12)//1)
if __name__=='__main__':main()
