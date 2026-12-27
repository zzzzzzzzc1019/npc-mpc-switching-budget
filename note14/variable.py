"""Unbounded two-coefficient diagnostic on every strict single-price loss row.
All nontrivial comparisons use integer enclosures and independent decisions.
A contour point is not classified as uniquely selectable.
"""
from frozen import *
from loss import mincap
from fractions import Fraction as F
from collections import Counter
A=list(itertools.product((-1,0,1),repeat=3))
opts=[[(j,sum(abs(a-b) for a,b in zip(s,t))) for j,t in enumerate(A)
       if max(abs(a-b) for a,b in zip(s,t))<=1] for s in A]
def envelope(book,j,inside):
    # Compare x+v*y+z*m, z=10^12 q/600.
    # inside needs strict inequalities, outside admits all possible tie rules.
    m,x,y=book[j]
    if not m:return True
    bump=-1 if inside else 1
    lower=[(0,0)];upper=[];lines=[]
    for i,(n,u,w) in book.items():
        if i==j:continue
        a=u-x+bump;b=w-y+bump
        if n==m:lines.append((a,b))
        else:
            h=6//(m-n)
            (upper if m>n else lower).append((a*h,b*h))
    for a,b in upper:
        for c,d in lower:lines.append((a-c,b-d))
    lo,den=0,1;hi,hd=1,0
    for a,b in lines:
        if b>0:
            if -a*den>b*lo:lo,den=-a,b
        elif b<0:
            if not hd or a*hd<hi*(-b):hi,hd=a,-b
        elif a<0 or (inside and not a):return False
    if not hd:return True
    return lo*hd<hi*den if inside else lo*hd<=hi*den
def diagnose(row,g,r):
    tag,k,n,s,*data=row
    assert len(data)==2*len(opts[s])
    book={j:(m,x,y) for (j,m),x,y in zip(opts[s],data[::2],data[1::2])}
    a={j:6*(100*x+n*y) for j,(m,x,y) in book.items()}
    eps=6*(100+n);base=min(a.values())
    v={j:x-base for j,x in a.items()}
    for i in range(4):
        z=min(v[j] for j in v if book[j][0]==i)
        assert z-eps<=1000*(g[i]+1) and z+eps>=1000*g[i]
    e=min(g[:r+1]);target=min((j for j in v if book[j][0]<=r),key=lambda j:(v[j],book[j][0],j))
    # Two-sided certification. Never infer a strict gap from rounded equality.
    lower=next(j for j in sorted(v,key=v.get) if book[j][0]<=r and envelope(book,j,False))
    upper=next(j for j in sorted(v,key=v.get) if book[j][0]<=r and envelope(book,j,True))
    U=v[upper]+eps;L=v[lower]-eps
    assert U>=L and e>0 and upper==lower,(tag,k,r,lower,upper)
    same=target==upper
    if same:
        # All common-mode zero states have the same X,Y by exact current centering.
        assert all(v[j]>v[upper]+eps or j==upper or book[j][0]>r or
                   ({j,upper}<={0,13,26} and book[j][1:]==book[upper][1:]) for j in v)
    else:
        assert L>1000*(e+1),(tag,k,r,L,e)
    return same,F(L,1000*(e+1)),F(U,1000*e),target,upper,L,U
def rows(file):
    with gzip.open(here/(file+'_angles.csv.gz'),'rt',encoding='ascii') as f:
        z=csv.reader(f)
        assert next(z)==['id','k','v100','old','Xlo12_Ylo12_by_legal_ID']
        for row in z:yield [row[0],*map(int,row[1:])]
def verify(file,write=False):
    sub=rows(file)
    c=Counter();high={};best={};tags=[]
    with (here/(file+'_stats.csv')).open() as f:
        baseline={r['id']:r for r in csv.DictReader(f)}
    with gzip.open(here/(file+'.csv.gz'),'rt',encoding='ascii') as f:
        z=csv.reader(f);next(z)
        for tag,group in itertools.groupby(z,lambda t:t[0]):
            data=list(group);spent=0;ok=True
            h1=[];h2=[];eh=[];ew=[]
            for k,row in enumerate(data):
                if k>=2000:spent-=int(data[k-2000][3])
                left=1777-spent
                g=list(map(int,row[4:]))
                rec=None
                low=[1000*min(g[:r+1]) for r in (0,1,2)]
                up=[v+1000 if v else v for v in low]
                if min(g[:2])>0:
                    out,inner,_=bounds(g)
                    for r in (1,2):
                        e=min(g[:r+1]);w=min(g[j] for j in out if j<=r)
                        assert w==min(g[j] for j in inner if j<=r)
                        if w<=e+1:
                            assert w==e
                            continue
                        if rec is None:
                            rec=next(sub)
                            assert rec[:3]==[tag,k,int(row[1])]
                        same,l,h,t,j,l0,h0=diagnose(rec,g,r)
                        if not same:low[r],up[r]=l0,h0
                        assert l<=F(w+1,e)
                        keys=['cap'+str(r)]
                        if k>=1999 and r==left:
                            keys+=['live']
                            if ok:keys+=['no_prior_overrun']
                        for key in keys:
                            c[key,'tested']+=1
                            c[key,'recovered']+=int(same)
                            c[key,'still_gap']+=int(not same)
                            if key not in high or l>high[key][0]:
                                high[key]=(l,h,tag,k,r,t,j)
                            if key not in best or w*best[key][0]>best[key][1]*e:
                                best[key]=(e,w,tag,k,r,t,j,same)
                h1.append(low);h2.append(up)
                eh.append([min(g[:r+1]) for r in (0,1,2)])
                spent+=int(row[3]);ok=ok and spent<=1777
            t1,_=mincap(h1,1777,2000)
            t2,_=mincap(h2,1777,2000)
            e=1000*int(baseline[tag]['epsFloor'])
            w=1000*int(baseline[tag]['realLo'])
            assert 0<e<=t1<=t2<=w+10000
            # Equality is accepted only if the winning cap is an E-cell
            # and no altered row could move either side of it.
            if t1<=e+1000:
                assert t1==e and t2==e+1000
                assert all(a==e and b==a+1000 and g*1000==e
                           for low,up,raw in zip(h1,h2,eh) for a,b,g in zip(low,up,raw)
                           if a<=e+1000 and b>=e)
            tags.append((tag,e,t1,t2,w))
    assert next(sub,None) is None
    o=io.StringIO();writer=csv.writer(o,lineterminator='\n')
    writer.writerow('id E_floor12 jointLo12 jointHi12 priceOnly_floor12'.split())
    writer.writerows(tags)
    path=here/(file+'_joint.csv')
    if write:path.write_bytes(o.getvalue().encode('ascii'))
    else:assert path.read_bytes()==o.getvalue().encode('ascii')
    print(file,'joint/E strictly higher',sum(l>e+1000 for _,e,l,h,w in tags),
          'highest lower ratio',max((l/(e+1000),tag) for tag,e,l,h,w in tags),
          'improved over price-only',sum(h<w for _,e,l,h,w in tags))
    for key,v in high.items():
        print(file,key,[c[key,t] for t in ('tested','recovered','still_gap')],'witness',float(v[0]),float(v[1]),*v[2:],
              'highest fixed-v case',*best[key][2:])
if __name__=='__main__':
    for file in [x for x in sys.argv[1:] if x!='--build'] or ['original','confirmation']:
        assert file in ('original','confirmation')
        verify(file,'--build' in sys.argv)
