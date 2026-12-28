"""Three-witness extension and why the same three words cannot certify all of a larger box.
This does not prove improvement at an uncovered point.
"""
from dualcheck import *
U=5131853413636
def p(x,y):return F(x),F(y)
a,b,c,d=map(F,('7421.436','7423.5','7423.52581','7425.8538'))
l,r=map(F,('1.046755','1.050169'))
P,Q,T,W=(F('1.04742368'),a),(F('1.047830'),b),(r,c),(l,b)
polys=[[(l,a),P,Q,W],[P,(r,a),T,Q],[W,Q,T,(r,d),(l,d)]]
miss={'qLow':p('1.04742335','7421.435'),'qHigh':p('1.046755','7425.854'),
      'vLow':p('1.046753','7423.48799'),'vHigh':p('1.050170','7423.52581')}
def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def area(poly):
    assert all(orient(poly[i-1],t,u)>0 for i,t in enumerate(poly) for u in poly if u not in (t,poly[i-1]))
    return sum(orient((0,0),poly[i-1],x) for i,x in enumerate(poly))/2
def verify():
    assert a<7422<b<c<7424<d and l==fixed(1046755)<fixed(1050133)<r
    assert l<P[0]<Q[0]<r
    assert sum(area(p) for p in polys)==(r-l)*(d-a)
    assert all(all(l<=x<=r and a<=y<=d for x,y in poly) for poly in polys)
def disprove(v6,q,e4,word):
    x,h,s=x0,h0,s0;news={}
    for k,(e,ne,r) in enumerate(sources(),30):
        row=cells(x,h,s,e,ne,r)
        winner=word[k-30]
        a,m,I,_,Z,_=next(t for t in row if t[0]==winner)
        for key,pt in miss.items():
            if key in news:continue
            n,v,u=ints(*pt)
            j,m1,_,I1,_,Z1=select(row,(n,v,u))
            loss=(I-I1)*n+(m-m1)*u+(Z-Z1)*v
            if j!=a and loss>0:
                news[key]=(key,v6,q,e4,k,a,j,loss*10**15//(600*SS*n))
        if len(news)==len(miss):break
        x,h=step(x,h,s,e,e4);s=a
    assert set(news)==set(miss),set(miss)-set(news)
    return news.values()
def main():
    verify()
    area_ratio=(r-l)*(d-a)/(F('0.003378')*2)
    print('area',float((r-l)*(d-a)),'ratio',float(area_ratio))
    with (here/'larger.csv').open('w',newline='') as f,(here/'outside.csv').open('w',newline='') as g:
        w=csv.writer(f);w.writerow(cols)
        z=csv.writer(g);z.writerow('probe v6 q e4 k winner challenger lost15'.split())
        for (v6,q,e4,_),poly in zip(original(),polys):
            ans,cmd=replay(v6,q,e4,poly,trace=True)
            assert ans[3]>U if e4!=7048 else ans[3]==U-1
            assert ans[-1]>0
            w.writerow(ans);print(ans,flush=True)
            z.writerows(disprove(v6,q,e4,cmd))
if __name__=='__main__':main()
