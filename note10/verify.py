"""Read-only numerical checks for Note 10. Python 3.10+ with NumPy."""
import csv
import math
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
Q = (12715, 12720, 12761, 12770, 12802, 12820, 12828, 12837)
if not __debug__:
    raise RuntimeError("Enable Python assertions.")


def rows(name):
    with (ROOT / (name + ".csv")).open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def intervals(name):
    data = rows("intervals")
    assert [int(r["k"]) for r in data] == list(range(30,4000))
    lo = np.array([int(x[name+"_lo"]) for x in data], dtype=np.int64)
    # A sentinel strictly above all tested codes plus perturbations.
    hi = np.array([int(x[name+"_hi"]) if x[name+"_hi"] != "inf" else 10**12
                   for x in data], dtype=np.int64)
    assert np.all(lo <= hi)
    return lo,hi


def summaries():
    w = rows("weights")
    assert len(w)==9
    for v in w:
        score=sum(float(v[k])/float(w[0][k]) for k in ("rmsV","rmseA","kHz"))/3
        assert abs(score-float(v["F"]))<1e-12
    assert min(w,key=lambda x:float(x["F"]))["group"]=="8"
    runs = {row["run"]: row for row in rows("runs")}
    for row in runs.values():
        target=runs[row["same_except_code"]]
        assert all(row[k]==target[k] for k in ("max_window","total","peakV","rmseA","rmseA_refA"))
    for error in ["rmseA","rmseA_refA"]:
        assert all(float(runs[n][error])<float(runs["A"][error]) for n in ("C2956","Y"))
        assert float(runs["C2957"][error])>float(runs["A"][error])
    delta={int(v["start"]):int(v["Y"])-int(v["A"]) for v in rows("windows")}
    assert sorted(delta.values())==[-2]+[-1]*6
    print("Reported summaries consistent. Raw waveform comparisons are not rerun.")


def reduced():
    # Recheck the supplied class summary, not completeness of the physical tree.
    rr=[{key:int(v) for key,v in row.items()} for row in rows('reduced')]
    assert len(rr)==3947
    for a in rr:
        assert min(a['c0'],a['c1'],a['c2'])>=0
        assert a['Kmin']==next(k for k in range(3) if a['c'+str(k)])
        assert 0<a['peak_hi_80']<=8<<80 and 0<a['sse_lo_104']<=a['sse_hi_104']
        assert 0<=a['M']<=1710
    for h in range(3):
        assert sum(a['c'+str(h)] for a in rr)==8*7**h*math.comb(3969,h)
        feasible=sorted((a for a in rr if a['Kmin']<=h),key=lambda a:a['sse_lo_104'])
        assert min(a['M'] for a in feasible)==[1693,1675,1669][h]
        assert feasible[0]['sse_hi_104']<feasible[1]['sse_lo_104']
        lo=math.isqrt(feasible[0]['sse_lo_104']*10**24//(6000<<104))
        hi=math.isqrt(feasible[0]['sse_hi_104']*10**24//(6000<<104))+1
        assert lo==[1104160478116,1099342961798,1099137698917][h] and hi==lo+1
        print('Reduced h, RMSE bounds in 1e-12 A:',h,lo,hi)


def graphs():
    """Compare graph formula with per-slot DP, for each labeled graph and addition subset."""
    cases=ng=extra=0
    for n in range(1,6):
        edges=list(combinations(range(1,n+1),2))
        for e in range(1<<len(edges)):
            E=[uv for j,uv in enumerate(edges) if e>>j&1]
            slots=[(0,0)]
            for u,v in E:
                slots.extend([(1,2*u),(2*u,2*v),(2*v,2*n+1),(0,0)])
            ng+=1
            for m in range(1<<n):
                selected={u for u in range(1,n+1) if m>>(u-1)&1}
                codes={0,*range(1,2*n+2,2)}|{2*u for u in selected}
                dp={0:0}
                for l,h in slots[1:]:
                    change=1+min(dp.values())
                    dp={q:min(dp.get(q,change),change) for q in codes if l<=q<=h}
                cover=sum(u in selected or v in selected for u,v in E)
                assert min(dp.values())==4*len(E)-cover
                if n <= 3:
                    for J,r in [(1,2),(2,1)]:
                        expanded=[]
                        for a,b in slots:
                            if expanded:
                                expanded.extend([(0,2*n+1+2*r)]*(2*J))
                            expanded.extend([(a,b+2*r)]*(2*J+1))
                        lo,hi=map(np.array,zip(*expanded))
                        assert guarded(lo,hi,[x+r for x in codes],r,J)==min(dp.values())
                        extra+=1
                cases+=1
    print('Graphs, fixed-dictionary comparisons:',ng,cases)
    print('Padded nonzero-error comparisons:',extra)

def guarded(l,u,codes,r,J):
    """Exact minimum updates by segmentation, without using a critical pair.
    At each cut, dp is the minimum segment count for that prefix. A run ending
    at j can start after its last forbidden nominal sample. Use the union of
    the start ranges over codes and a deque for the sliding minimum over dp.
    """
    from collections import deque
    n=len(l)
    inf=n+1
    # start[j] = earliest valid nominal start of a segment ending just before j.
    start=np.full(n+1,n,dtype=int)
    for code in codes:
        valid=(l+r<=code)&(code<=u-r)
        forbidden=np.flatnonzero(~valid)
        if not len(forbidden): return 0
        diff=np.zeros(n+1,dtype=int)
        np.add.at(diff,np.maximum(forbidden-J,0),1)
        np.add.at(diff,np.minimum(forbidden+J+1,n),-1)
        last=np.maximum.accumulate(np.where(diff.cumsum()[:-1]>0,np.arange(n)+1,0))
        start[1:]=np.minimum(start[1:],last)
    dp=[inf]*(n+1)
    best=deque()
    added=0
    for j in range(J+1,n+1):
        upper=j-(J+1 if j==n else 2*J+1)
        while added<upper:
            added+=1
            if dp[added]>=inf:continue
            while best and dp[best[-1]]>=dp[added]: best.pop()
            best.append(added)
        while best and best[0]<start[j]:best.popleft()
        if start[j]==0:dp[j]=1
        elif best:dp[j]=dp[best[0]]+1
    return dp[n]-1 if dp[n]<inf else float('inf')

def tiny():
    """Directly enumerate binary schedules and all time shifts for n <= 6."""
    from itertools import product
    count=0
    for n in range(1,7):
        for J in (0,1,2):
            tables=[]
            for seq in product((0,1),repeat=n):
                cut=[i for i in range(1,n) if seq[i]!=seq[i-1]]
                outcomes=set()
                for shifts in product(range(-J,J+1),repeat=len(cut)):
                    edges=[0]+[p+s for p,s in zip(cut,shifts)]+[n]
                    if any(b<=a for a,b in zip(edges,edges[1:])):break
                    outcomes.add(tuple(seq[0]^(i%2) for i,(a,b) in enumerate(zip(edges,edges[1:])) for _ in range(b-a)))
                else:tables.append((len(cut),outcomes))
            for word in product(((0,0),(0,1),(1,1)),repeat=n):
                lo,hi=map(np.array,zip(*word))
                brute=min((cost for cost,outs in tables if all(all(a<=q<=b for (a,b),q in zip(word,s)) for s in outs)),default=float('inf'))
                assert guarded(lo,hi,[0,1],0,J)==brute
                count+=1
    print('Exhaustive binary interval / jitter cases:',count)

def replay():
    l,u=intervals('Y')
    q=np.array(Q)
    room=np.minimum(q-l[:,None],u[:,None]-q)
    for r in range(48):
        dp=np.where(room[0]>=r,0,100000)
        for v in room[1:]:
            dp=np.where(v>=r,np.minimum(dp,1+dp.min()),100000)
        assert dp.min()==next(k for maxr,k in [(0,1),(3,2),(7,3),(12,4),(14,5),(46,6),(47,100000)] if r<=maxr)
    # For each possible update, exact nominal integer intersections before and after it.
    ts=np.arange(31,4000)
    pl=np.maximum.accumulate(l)[:-1]
    pu=np.minimum.accumulate(u)[:-1]
    sl=np.maximum.accumulate(l[::-1])[::-1][1:]
    su=np.minimum.accumulate(u[::-1])[::-1][1:]
    def ok(a,b,r):
        return ts[(pl+r<=a)&(pu-r>=a)&(sl+r<=b)&(su-r>=b)]
    assert sum(len(ok(a,b,0)) for a in q for b in q if a!=b)==3813
    possible={(int(a),int(b)):(int(t[0]),int(t[-1]),len(t)) for a in q for b in q
              if a!=b and len(t:=ok(a,b,0))}
    assert possible=={(12761,b):(left,3981,3982-left) for b,left in
                      [(12770,1257),(12802,2957),(12820,3961),(12828,3961),(12837,3961)]}
    for r in range(1,4):
        high,lows=set(q[2:]),set(q[:2])
        assert [set(q[room[k-30]>=r]) for k in (916,1256,2003)]==[high,lows,high]
        for start,stop,code in [(30,1255,12770),(917,2002,12720),(1257,3999,12770)]:
            assert l[start-30:stop-29].max()+r<=code<=u[start-30:stop-29].min()-r
        last=3981 if r<=2 else 3632
        added=12759 if r<=2 else 12758
        assert np.array_equal(ok(added,12770,r),np.arange(1257,last+1))
        assert u[1256-30]-r < l[last-30]+r
        assert (pl[last-31]+r,pu[last-31]-r)=={1:(12757,12760),2:(12758,12759),3:(12751,12758)}[r]
        assert ((q>=pl[last-31]+r)&(q<=pu[last-31]-r)).sum()==0
        jc=(last-1257)//2
        assert guarded(l,u,q,r,169)==2
        assert guarded(l,u,q,r,170)==float("inf")
        assert guarded(l,u,(*q,added),r,jc)==1
        assert guarded(l,u,(*q,added),r,jc+1)==float("inf")
        print('r, upper J with one added, first-code choices for widest single cut:',r,(last-1257)//2,pl[last-31]+r,pu[last-31]-r)
    la,ua=intervals('A')
    assert np.all((la<=12761)&(ua>=12761))
    assert list(np.flatnonzero((la>12820)|(ua<12820))+30)==[1256,1398,2360,2406,2956,3960,3981]
    assert list(np.flatnonzero((la>12770)|(ua<12770))+30)==[1256,3981]
    for row in rows("runs"):
        if row["same_except_code"] not in ("A","Y"):continue
        lo,hi = (la,ua) if row["same_except_code"]=="A" else (l,u)
        cut = int(row["cut"]) if row["cut"]!="-" else 4000
        z = np.where(np.arange(30,4000)<cut,12761,int(row["final_code"]))
        assert np.all((lo<=z)&(z<=hi))
    last=np.flatnonzero((la>q.min())|(ua<q.max()))[-1]+30
    assert last==3981
    print('Last possible command divergence on A:',last)
if __name__=='__main__':
    graphs()
    tiny()
    replay()
    reduced()
    summaries()
    print("PASS")
