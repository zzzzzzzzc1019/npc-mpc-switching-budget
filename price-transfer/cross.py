"""Slower redundant checks on failed intervals, independent enumeration of
active minima for the three incompatible rows, and a small integer audit.
"""
from bank import *
from itertools import product

def check_grid():
    # d=3, p=1. This tests ties and all strict minima on a finite grid.
    n=0;strict_total=0;ties=0
    for a in product(range(7),repeat=4):
        best=min(a);h=[min(a[:i+1])-best for i in range(4)]
        prices=[max(F(0),min(max(F(a[i]-a[j],j-i) for j in range(r+1,4))
                          for i in range(r+1))) for r in range(3)]
        # Pool adjacent blocks until block means are non-increasing.
        blocks=[]
        for i in range(3):
            blocks.append((a[i]-a[i+1],1))
            while len(blocks)>1 and F(*blocks[-2])<F(*blocks[-1]):
                x,y=blocks.pop();u,z=blocks.pop()
                blocks.append((x+u,y+z))
        assert prices==[max(F(0),F(x,y)) for x,y in blocks for _ in range(y)]
        for r in range(4):
            cv=sum(prices[r:])
            assert cv<=h[r]
            dual=max(min(a[j]+p*(j-r) for j in range(4))-best for p in [F(0),*prices])
            assert dual==cv
        def E(x):return min(i for i in range(4) if a[i]<=best+x)
        z=min(a[i]+i for i in range(4))
        A=[i for i in range(4) if a[i]+i==z]
        for t in A:
            d=a[t]-best
            assert 0<=d<=3-t and E(d)==t
            if len(A)==1:
                strict_total+=1
                assert E(max(1,d))==t
            else:ties+=1
            n+=1
    print('integer scores',7**4,'minimizers',n,'strict',strict_total,'tied',ties)
    for a,winner in [((1,0,4,4),1),((2,1,0,4),1),((3,2,1,0),1),((3,3,3,0),0)]:
        t=min([1,0,2,3],key=lambda i:a[i]+i)
        assert t==winner
        print('tie example',a,'m',t,'start',a[t]-min(a),'stop',min(a[:t])-min(a) if t else None)

def second_sweep():
    for v,w in [('.4','.005'),('.8','.006'),('1.5','.008')]:
        *_,path=run(F(v),F(w),F('70.03'))
        result=flex(path,F(v))
        for j,(l,r,_,_) in enumerate(result[:-1]):
            assert not outer(path[l:r+1],'E')
        print('cross-checked',len(result)-1,'rejected segments for v',v,flush=True)

if __name__=='__main__':
    check_grid()
    if '--long' in sys.argv:second_sweep()
    print('PASS')
