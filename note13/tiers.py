"""All optima and runner-up ties from partial ordered-trajectory data.
No random sampling. Gaps and comparisons are on 1e-12 MSE integer bands.
"""
from tables import load,root,csv,sys
from math import inf,sqrt
from collections import deque,defaultdict
def val(z):return inf if z[5] else z[9]
N=range(30,151,5)
def sweep(row,r):
    d=deque()
    for i,t in enumerate(row):
        while d and row[d[-1]]<=t:d.pop()
        d.append(i)
        if d[0]<i-2*r:d.popleft()
        if i>=2*r:yield row[d[0]],4000+i-r
def canonical(rows,points):
    pool={}
    for z in rows:
        n,l,e,h,k,bad,m,d,a,b=z
        assert 7000<=e<=13000 and 4000<=l<=h<=7800 and n in N
        if e not in points:continue
        validate(z)
        if (n,e,h) in pool:
            old=pool[n,e,h];assert old[4:]==z[4:]
            if old[1]<=l:continue
        pool[n,e,h]=z
    return sorted(pool.values())
def validate(z):
    n,l,e,h,k,bad,m,d,a,b=z
    assert n in N and 4000<=l<=h<=7800 and 30<=k<=3999
    # Metadata checks only. The voltage lower bound requires trace replay.
    assert bad==('M' if m>1777 else '')+('V' if d>8000000000 else '')
    if bad:assert a==b==''
    else:assert k==3999 and 0<=a and a+1==b
class Table:
    def __init__(self,extra,step,add=()):
        self.step=step;self.G=set(range(7000,13001,step)).union(add)
        assert 10000 in self.G and 13000 in self.G
        self.pool=canonical(extra,self.G)
        self.data=defaultdict(dict)
        self.lows={v:[-1]*3801 for v in N}
        self.base={v:[-1]*3801 for v in N}
        def take(z,b):
            validate(z)
            n,l,e,h=z[:4];t=val(z)
            for q in range(l,h+1):
                assert e not in self.data[n,q]
                self.data[n,q][e]=z
                self.lows[n][q-4000]=max(t,self.lows[n][q-4000])
                if b:self.base[n][q-4000]=self.lows[n][q-4000]
        for z in load(root/'base.csv.gz'):take(z,True)
        assert len(self.data)==95025 and all(set(d)=={7000,10000,13000} for d in self.data.values())
        for z in self.pool:
            assert z[2] not in (7000,10000,13000)
            take(z,False)
    def rank(self,r,levels=2,save=None):
        # Lower bounds on every feasible-radius center. Resolve the smallest ranks.
        vals=sorted((z,n,c) for n in N for z,c in sweep(self.lows[n],r) if z<inf)
        ts=sorted(set(z[0] for z in vals))[:levels]
        assert len(ts)==levels
        ans=[];targets=set()
        for u in ts:
            group=[(n,c) for t,n,c in vals if t==u]
            same=None
            for n,c in group:
                hot=set()
                for q in range(c-r,c+r+1):
                    entries=self.data[n,q]
                    assert set(entries)==self.G,('missing',r,n,c,q,len(entries),u)
                    targets.add((n,q))
                    for z in entries.values():
                        assert val(z)==u or val(z)<=u-2
                        if val(z)==u:hot.add(z)
                assert len(hot)==1,('uncertified tie',r,n,c,hot)
                if same is None:same=hot
                assert hot==same,('unproved equality',r,group)
            assert all(t>=u+2 or t<=u for t,_,_ in vals)
            hit=next(iter(same))
            ans.append((u,group,hit))
        # Minimal extra records in this given pool for the union of the first ranks.
        t=ts[-1];upper={z for n,q in targets for e,z in self.data[n,q].items() if e not in (7000,10000,13000)}
        strict=set()
        for n in N:
            required={c for z,c in sweep(self.base[n],r) if z<t+2}
            for u,group,_ in ans:
                required.difference_update(c for v,c in group if v==n)
            if not required:continue
            pool=[z for z in self.pool if z[0]==n and val(z)>=t+2]
            todo=sorted(required);anchors=[]
            while todo:
                a=todo[0]
                z=max((z for z in pool if z[1]-r<=a<=z[3]+r),key=lambda z:z[3])
                strict.add(z);anchors.append(a);todo=[c for c in todo if c>z[3]+r]
            assert all(sum(z[1]-r<=a<=z[3]+r for a in anchors)<=1 for z in pool)
        assert not (upper&strict)
        if save is not None:save.update(upper|strict)
        return ans,len(upper),len(strict)
def ranges(g):
    blocks=[]
    for n,c in sorted(g):
        if blocks and blocks[-1][0]==n and blocks[-1][2]==c-1:blocks[-1][2]=c
        else:blocks.append([n,c,c])
    return '|'.join(str(n)+'/'+str(l)+('-'+str(h) if h>l else '') for n,l,h in blocks)
def audit(data,step,last,levels=2,save=None,add=()):
    model=Table(data,step,add)
    prev=None
    for r in range(last+1):
        ranks,up,down=model.rank(r,levels,save)
        t,g,_=ranks[0]
        if prev is not None:
            ot,og=prev
            inner=[(n,c) for n,c in og if (n,c-1) in og and (n,c+1) in og]
            assert ((t==ot and g==inner) if inner else t>ot)
        prev=t,g
        yield (len(model.G),r,up,down,*[x for value,group,h in ranks for x in (value,round(sqrt(value/1e12),10),ranges(group),h[2])])
def report(label,step,last,levels,extra=()):
    records=load(root/f'cert{label}.csv.gz')
    rows=list(audit(records,step,last,levels,None,extra))
    with (root/f'tiers{label}.csv').open() as fp:
        saved=list(csv.reader(fp))
    assert saved[1:]==[list(map(str,r)) for r in rows],label
    return rows
if __name__=='__main__':
    sets=[(61,100,25,2),(601,10,12,2),('602M',10,0,1,[12978]),
          ('602V',10,0,1,[7318]),(608,10,0,1,[7318,7424,7503,7538,12794,12851,12978]),
          (6001,1,0,2)]
    for params in sets:
        for row in report(*params):print(params[0],*row)
