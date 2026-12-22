import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Second-round targeted tests. Run with Python 3.10+ and assertions enabled."""
from pathlib import Path
import sys,csv


from kernel import *
from decimal import Decimal,getcontext
from itertools import pairwise
getcontext().prec=35
def dec(q):
    return Decimal(q.numerator)/q.denominator

middle=((10,11,11,14,11),(11,10,11,14,11))
end=((1,11,11,23,11),(10,11,14,11,11))
paths=[(11,)*5+(14,11,10,11,14,11)+a+b for a in middle for b in end]
for j,p in enumerate(paths):
    costs=[next(m for m,t in legal[s] if t==a) for s,a in zip((13,)+p,p)]
    assert (sum(costs[:20]),sum(costs))==((16,16) if j%2 else (18,20))

def scores3(box):
    y=inv(box)
    pairs=[]
    for index,k,cheap,best in [(0,11,11,1),(0,16,10,1),(2,16,10,1)]:
        state=init()
        s=13
        for j,t in enumerate(paths[index][:k]):
            state=step(state,s,j,y,True)
            s=t
        pool={t:(m,v,g,d) for t,m,v,g,d in scores(state,s,k,True) if v}
        m,ok,g,dg=pool[best]
        c,okc,f,df=pool[cheap]
        assert ok==okc==2 and m>c
        assert all(t==best or h[0]>g[1] for t,(_,_,h,_) in pool.items())
        # For the word constrained to these four paths, the more expensive
        # move count cannot be chosen once 'cheap' is admitted.
        assert all(next(mv for mv,t in legal[s] if t==p[k])>c
                   for p in ([paths[0]] if k==11 else [paths[index]]))
        pairs.append((sub(f,g),sub(df,dg)))
    return pairs

def local(box,rows,depth=0):
    a,b=box
    try:
        pairs=scores3(box)
        (l,dl),(d,dd),(u,du)=pairs
        assert dd[1]<dl[0] and du[1]<dl[0],'slope'
        lo=min(v[0] for v,_ in pairs)-1
        hi=max(v[1] for v,_ in pairs)+1
        assert 0<lo<hi<X
        for n,bb,row in rows:
            assert all(sum(map(int,w))>bb for x,y,w,p in row if x<=lo),'below'
            assert all(sum(map(int,w))<=bb for x,y,w,p in row if y>=hi),'above'
            assert all(p in [s[:n] for s in paths] for x,y,w,p in row if x<=hi and y>=lo),'other'
        return [(a,b,depth,lo,hi,dl[0]-dd[1],dl[0]-du[1])]
    except AssertionError:
        if depth>=7:
            print('unresolved',box,flush=True)
            raise
        out=[]
        for subbox in [(a,(a+b)/2),((a+b)/2,b)]:
            r=list(tree(subbox,21))
            out+=local(subbox,[(20,17,r[19]),(21,18,r[20])],depth+1)
        return out

def isolate(i,start,end):
    def sign(e):
        data=scores3((e,e))
        h=sub(data[i][0],data[0][0])
        assert h[0]>0 or h[1]<0
        return h[0]>0
    assert not sign(start) and sign(end)
    a,b=start,end
    for _ in range(42):
        m=(a+b)/2
        if sign(m):
            b=m
        else:
            a=m
    print('U=L' if i==2 else 'D=L',dec(a),dec(b),'exact',a,b,flush=True)
    return a,b

def load():
    tasks={}
    with (Path(__file__).with_name('extra.csv')).open() as src:
        for n,a,b,ok in list(csv.reader(src))[1:]:
            tasks.setdefault((F(a),F(b)),{})[int(n)]=ok=='True'
    for n in (20,21):
        parts=sorted(k for k,v in tasks.items() if n in v)
        assert parts[0][0]==F('.7') and parts[-1][1]==F('1.3') and all(i[1]==j[0] for i,j in pairwise(parts))
    return tasks

def solve():
    tasks=load()
    keys=sorted(k for k,v in tasks.items() if not all(v.values()))
    assert len(keys)==32 and all(tasks[k]=={20:False,21:False} for k in keys)
    assert all(i[1]==j[0] for i,j in pairwise(keys))
    a,b=keys[0][0],keys[-1][1]
    print('special range',a,b,flush=True)
    p,q=isolate(2,a,b)
    r,s=isolate(1,a,b)
    assert q<F('1.245')<r
    print('length between',dec(r-q),dec(s-p),flush=True)
    print('L,D,U at 1.245',[(dec(F(x,S)),dec(F(y,S))) for (x,y),_ in scores3((F('1.245'),)*2)],flush=True)
    boxes=[]
    for key in keys:
        rows=list(tree(key,21))
        boxes+=local(key,[(20,17,rows[19]),(21,18,rows[20])])
    assert boxes[0][0]==a and boxes[-1][1]==b and all(i[1]==j[0] for i,j in pairwise(boxes))
    print('local leaves, max splits, derivative margins',len(boxes),max(v[2] for v in boxes),min(v[-2] for v in boxes)/S,min(v[-1] for v in boxes)/S,flush=True)
    with Path(__file__).with_name('local.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['ell0','ell1','depth','lower_scaled','upper_scaled','dL-dD','dL-dU'])
        w.writerows(boxes)

if __name__=='__main__':
    assert __debug__
    solve()
