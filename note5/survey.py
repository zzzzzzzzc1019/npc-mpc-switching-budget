from npc3_prefix import split,signal,H
from itertools import pairwise

def layers(ell,n):
    row=[(((0,0),None,signal(0),(0,0),13,()),())]
    for k in range(n):
        row=[(kid,a+(kid[-2],)) for node,a in row for kid in split(node,k,(ell,ell))]
        assert row[0][0][0]==(0,0) and row[-1][0][1] is None
        assert all(x[0][1]==y[0][0] and x[0][-1]>y[0][-1] for x,y in pairwise(row))
        yield [(''.join(map(str,w)),act,l[0],r[1] if r else 417*H,l[1],r[0] if r else 417*H)
               for (l,r,_,_,_,w),act in row]
