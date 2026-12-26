"""Extremal tests for count-first versus work-first (abstract ordered prefix trees)."""
from certificate import solve,brute
def example(m,h,early=False):
    assert m>=2
    n=6*m-1
    f=list(range(n))
    # r=1, optimum 2 attained only at center 1. A lower witness is any leaf >=2.
    # Each group of 5 leaves shares a long stem. Gap leaves have separate stems.
    # Binary spine tests identify the 2m-1 blocks. Pad to equal depth d.
    d=(2*m-2).bit_length()
    assert h>d+4
    H=[(d+4 if early and j%6!=5 else h) for j in f]
    if early:
        # All failures stop earlier except the gap. First upper block still needs
        # fully evaluated scores. Use the infeasible variant instead.
        f=[float('inf')]*n
    S=[0]
    for j in range(1,n):
        if j%6 in (0,5):
            k=2*(j//6)+(j%6==5)
            S.append(d+1-(k^(k-1)).bit_length())
        else:
            k=j%6
            S.append(H[j]+1-(k^(k-1)).bit_length())
    return list(range(n)),list(range(n)),H,S,f
def free_center(r,h):
    d=r.bit_length()
    u=(2*r).bit_length()
    assert h>d+u
    L=list(range(0,2*r,2))+list(range(2*r,4*r+1))
    R=[i-1 for i in L[1:]]+[4*r]
    H=[h]*len(L)
    S=[0]+[d+1-(i^(i-1)).bit_length() for i in range(1,r+1)]
    S+=[h+1-(i^(i-1)).bit_length() for i in range(1,2*r+1)]
    F=L.copy();F[r]=4*r+1
    return L,R,H,S,F
if __name__=='__main__':
    for r in (1,2,10,50):
        tab=free_center(r,10000)
        t,c,(a,b),ids=solve(tab,r)
        q,z,(u,w),other=solve(tab,r,True)
        assert t==q and c==r and z==3*r and a==r+1 and u==2*r+1
        print('free center',r,c,z,'ratio',b/w)
    for early in (False,True):
        for m in ([2,4,16,64,256] if not early else [2]):
            for h in ([100000] if not early else [100,1000,10000]):
                tab=example(m,h,early)
                if m==2 and h in (100,100000): brute(example(m,12,early),1)
                t,c,(a,b),ids=solve(tab,1)
                q,z,(u,w),other=solve(tab,1,True)
                assert t==q and c==z
                assert ids==([] if early else [0,1])+list(range(2,6*m-3,3))
                print('early',early,'groups',m,'depth',h,'count-first',a,b,'work-first',u,w,'ratio',b/w)
                if not early:assert b<2*w
