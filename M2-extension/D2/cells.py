"""Exact integer command cells of the stored four-group scores.
These are dyadic reconstructions of logged rows, not bounds on the true plant.
"""
from replay import load,F,choose,first,math

def cell(P,cmd,m,n):
    lo,hi=4000,7800
    left=right=None
    for k,(f,a) in enumerate(P[:n]):
        h=m[k]
        assert a[h]==cmd[k]
        for i in range(4):
            if h==i:continue
            x=(f[i]-f[h])/(h-i)
            tie=a[h]<a[i]
            if i>h:
                l=math.ceil(x) if tie else math.floor(x)+1
                if l>lo:lo,left=l,(k,a[h],a[i],x)
            else:
                u=math.floor(x) if tie else math.ceil(x)-1
                if u<hi:hi,right=u,(k,a[h],a[i],x)
    assert lo<=7054<=hi and left and right
    for q in (lo,hi):assert choose(P[:n],q)==(cmd[:n],m[:n])
    for q in (lo-1,hi+1):assert first(choose(P[:n],q)[0],cmd[:n])>=0
    # Different-count margins are affine; the minimum over integer codes
    # occurs at an endpoint. Same-count margins are absent from this table.
    gap=min(f[i]-f[h]+(i-h)*q for (f,a),h in zip(P[:n],m) for i in range(4) if i!=h for q in (lo,hi))
    return lo,hi,left,right,gap/6_000_000

def audit():
    runs,ledger,cmds,turns,pilots=load()
    goals={(24,4000):(7041,7057),(28,2567):(7039,7055),(28,4000):(7041,7055)}
    for (j,n),expect in goals.items():
        a=runs[j]
        assert a['arm']=='prune' and int(a['code'])==7054
        if n<4000:assert int(a['firstLossK'])==n-1
        lo,hi,l,r,margin=cell(pilots[j],cmds[j],turns[j],n)
        assert expect==(lo,hi)
        print(a['block'],n,lo,hi,'left',l[:3],'right',r[:3],'cross-count margin',float(margin))
    for b,j in (('P1',24),('P2',28)):
        for t in ledger:
            if t['arm']!='brute' or t['block']!=b:continue
            q,i=int(t['code']),int(t['id'])
            frozen=choose(pilots[j],q)[0]
            k=first(cmds[j],frozen)
            assert k==first(cmds[j],cmds[i])
            if k>=0:assert cmds[i][k]==frozen[k]
            print(b,'actual first divergence from anchor',q,k)
if __name__=='__main__':audit()
