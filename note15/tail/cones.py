"""Short exact-integer cross-check in homogeneous coordinates (no reciprocal variable)."""
from math import gcd
def clip(poly,a,b,c):
    signs=[a*t+b*u+c*z for t,u,z in poly]
    out=[]
    for n,p in enumerate(poly):
        u,v=signs[n-1],signs[n]
        if u*v<0:
            # Positive combination on the cut line. No division except common factors.
            witness=[abs(v)*x+abs(u)*y for x,y in zip(poly[n-1],p)]
            g=gcd(*witness)
            out.append(tuple(x//g for x in witness))
        if v>=0:out.append(p)
    return list(dict.fromkeys(out))

def prefix(o,h,end):
    """Only intended for the first few decisions before opening or cost pruning."""
    assert 30<=end<=100 and h>0
    D=o.D
    old=[(o.X,o.H,o.A,[(1,h,0),(0,1,0),(0,0,1)])]
    masks=[tuple(i for i,x in enumerate(s) if not x) for s in o.states]
    masks=[() if len(m)==3 else m for m in masks]
    def bound(n):return (1014*n+999)//1000+10**6
    visits=bad=0
    b=1
    for k,(e,ne,ref,_) in enumerate(o.sources(),30):
        b=bound(b);u=bound(b);tol=10**7*u*D
        nxt=[]
        for x,d,s,poly in old:
            visits+=1
            y,t=o.advance(x,d,s,e)
            cand=[]
            for j,m in o.allow[s]:
                z,a=o.advance(y,t,j,ne)
                cand.append((j,m,sum((p-q)**2 for p,q in zip(z,ref)),a*a,a))
            for j,m,I,Z,a in cand:
                p=poly
                for l,n,W,Y,_ in cand:
                    if l==j:continue
                    dz=0 if masks[j]==masks[l] else Y-Z+tol
                    p=clip(p,600*(W-I+tol),600*dz,(n-m)*D*D)
                    if not p:break
                if not any(w[0]>0 for w in p):continue
                if abs(a)>8*D+10*u:
                    bad+=1;continue
                nxt.append((y,t,j,p))
        old=nxt
        if k==end:return visits,len(nxt),bad,0,0

if __name__=='__main__':
    import tail
    tail.build()
    for h in tail.EARLY:
        stats=prefix(tail.o,h,100)
        assert stats==tail.EARLY[h]
        print(h,stats,flush=True)
