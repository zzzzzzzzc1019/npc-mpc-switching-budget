"""Where does the factor occur on measured states?
External v = recorded v. Allow an arbitrary real price at the current row.
Synthetic one-row caps 1/2 and actual available credit for the NEXT window.
"""
from frozen import *
from fractions import Fraction as F
from collections import Counter
def probe(name):
    peaks={};counts=Counter()
    with gzip.open(here/(name+'.csv.gz'),'rt',encoding='ascii') as f:
        r=csv.reader(f)
        assert next(r)=='id v100 price_or_cap m g0 g1 g2 g3'.split()
        for tag,group in itertools.groupby(r,lambda t:t[0]):
            series=list(group)
            assert len(series)==4000
            spent=0;prior_ok=True
            for k,(_,v,p,used,*vals) in enumerate(series):
                if k>=2000:spent-=int(series[k-2000][3])
                room=1777-spent
                g=list(map(int,vals))
                outer,inner,_=bounds(g)
                for key,b in [('cap1',1),('cap2',2),('live',room),('live_no_prior_overrun',room)]:
                    if key.endswith('overrun') and not prior_ok:continue
                    if key.startswith('live') and not (k>=1999 and 0<=b<=2):continue
                    counts[key,'all']+=1
                    e=min(g[:b+1])
                    if e==0:continue
                    counts[key,'positive']+=1
                    w=min(g[j] for j in outer if j<=b)
                    assert w==min(g[j] for j in inner if j<=b)
                    if w>e+1:counts[key,'strict']+=1
                    if w>(e+1)*2:counts[key,'gt2']+=1
                    lo,hi=F(w,e+1),F(w+1,e)
                    if key not in peaks or lo>peaks[key][0]:
                        peaks[key]=[lo,hi,tag,k,int(v),b,used,outer,g]
                spent+=int(used)
                prior_ok=prior_ok and spent<=1777
    for k,p in peaks.items():
        print(name,k,[counts[k,t] for t in ('all','positive','strict','gt2')],float(p[0]),float(p[1]),*p[2:])
    return peaks,counts
if __name__=='__main__':
    for s in sys.argv[1:] or ['original','confirmation']:
        assert s in ('original','confirmation')
        probe(s)
