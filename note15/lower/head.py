"""Certified necessary bands at one decision and a direct small-prefix cross-check."""
from fractions import Fraction as F
from pathlib import Path
import csv,sys,math
if not __debug__:raise RuntimeError('enable assertions')
sys.dont_write_bytecode=True
from low import d,clip,first,steps
base=Path(__file__).resolve().parent
def fixed(q):
    e,g,r=d.sources()[0]
    row=d.cells(d.x0,d.h0,d.s0,e,g,r)
    x,h=d.step(d.x0,d.h0,d.s0,e,10000)
    polys=[]
    for z in row:
        i,m,l,u,t,w=z
        _,h1=d.step(x,h,i,g,10000)
        if h1[0]>8*d.S or h1[1]<-8*d.S:continue
        poly=[(1,0,q),(0,1,0)]
        for j,n,_,a,_,b in row:
            if j!=i:poly=clip(poly,a-l,b-t,n-m)
            if not poly:break
        if any(k for k,*_ in poly):
            polys.append((i,min(F(v,k) for k,v,s in poly if k)))
    return min(v for i,v in polys)
def projection(qmin=0):
    e,g,r=d.sources()[0]
    row=d.cells(d.x0,d.h0,d.s0,e,g,r)
    x,h=d.step(d.x0,d.h0,d.s0,e,10000)
    cells=[]
    for t in row:
        j=t[0]
        _,d2=d.step(x,h,j,g,10000)
        if d2[0]>8*d.S or d2[1]<-8*d.S:continue
        p=steps([(1,0,qmin),(0,1,0),(0,0,1)],row,t)
        if not any(a for a,b,c in p):continue
        cells.append((j,p))
    return cells
def check():
    first()
    row=d.cells(d.x0,d.h0,d.s0,*d.sources()[0])
    _,_,_,h,_,z=next(t for t in row if t[0]==10)
    for i,p in projection():
        _,m,l,_,t,_=next(x for x in row if x[0]==i)
        intercept,slope=math.ceil(F(h-l,m)),math.ceil(F(z-t,m))
        assert (intercept<=4257 and slope<=14018) or (intercept<=-13335 and slope<=15264)
    print('Tighter first envelope <= max(4257+14018v, -13335+15264v)')
    codes=(0,4000,6283,6822,7054,7368,7392,7412,7415,7422,7423,7800,8323,12332,16376,20000)
    values=[(i,math.floor(fixed(i)*10**12)) for i in codes]
    print(values,flush=True)
    assert dict(values)[7423]==294853377205
    for qmin in (0,7054,7368,7423):
        polys=projection(qmin)
        low=min(F(v,t) for j,p in polys for t,v,z in p if t)
        print('q >=',qmin,'v >=',d.scaled(low),'*1e-12; admissible first commands',[i for i,_ in polys])
        assert d.scaled(low)==dict(values)[qmin]
    path=base/'initial.csv'
    if '--save' in sys.argv:
        with path.open('x',newline='') as f:
            t=csv.writer(f,lineterminator='\n');t.writerow(['q','vlo12']);t.writerows(values)
    else:
        with path.open() as f:assert [tuple(map(int,z)) for z in list(csv.reader(f))[1:]]==values
if __name__=='__main__':check()
