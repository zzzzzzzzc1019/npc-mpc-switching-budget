import sys
from pathlib import Path
sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
"""Attempt a gap-free cover. A cap is UNKNOWN and never discards a branch as safe."""
import sys,csv
from pathlib import Path
here=Path(__file__).resolve().parent

from npc4_physics import signal,stepI,H,Q,children
def attempt(box):
    center=Q(50331,2**24);r=Q(3,10**8)
    scale=10000*H
    states=[(signal(0),(0,0),13,int((center-r)*scale),int((center+r)*scale),0)]
    for k in range(2000):
        out=[]
        for i,d,s,l,h,c in states:
            a,b=stepI(i,d,k,s,box)
            for m,t,x,y in children(i,d,s,k,l,h):
                if c+m>1777:return k+1,'UNKNOWN_possible'
                if c+m+3*(1999-k)<=1777:continue
                out.append((a,b,t,x,y,c+m))
                if len(out)>64:return k+1,'UNKNOWN_cap'
        if not out:return k+1,'certified'
        states=out
    raise AssertionError
if __name__=='__main__':
    from collections import Counter
    cuts=[Q(7,10)+Q(3*j,320) for j in range(65)]
    assert cuts[-1]==Q(13,10)
    data=[(l,r,*attempt((l,r))) for l,r in zip(cuts,cuts[1:])]
    print(Counter(s for l,r,k,s in data),min(k for l,r,k,s in data),max(k for l,r,k,s in data))
    with (here/'cover.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow('low high step result'.split());w.writerows(data)
