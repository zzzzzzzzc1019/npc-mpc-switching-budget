"""Constructive, grid-free certificate for the 3970-row instance. See Proof.md for lower bounds.
All endpoint comparisons use directed decimal enclosures. Values here are in z*10^8.
"""
import csv
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
D=10**8
Q=(12715,12720,12761,12770,12802,12820,12828,12837)
cuts=(30,1099,1696,1961,2336,3423)
cases={'base_5eedc6':(tuple(range(30,4000,400)),(12715,12837)*5),
       'replay_f5f054':(cuts,(12715,12820,12715,12837,12720,12761)),
       'three_259fbb':(cuts,(12720,12828,12720,12837,12720,12828)),
       'two_8916f1':((30,1027,1621,1961,2336,3371),(12720,12837)*3)}

from binary import two_from_endpoints
if not __debug__:raise RuntimeError("Enable assertions")
with (root/'scores.csv').open() as f:
    R={int(x[0]):tuple(map(int,x[3:7])) for x in list(csv.reader(f))[1:]}
N=4000
assert list(R)==list(range(30,N))
def gap(i,j):
    # [lower,upper] bounds on twice critical radius: U_i - L_j
    return R[i][2]-R[j][1], R[i][3]-R[j][0]
def fits(k,z):
    a,b,c,d=R[k];v=z*D
    if b<=v<c:return True
    assert a>v or d<=v
    return False
def support(starts,J):
    assert starts[0]==30 and all(1+2*J<=b-a for a,b in zip(starts[1:],starts[2:]))
    assert len(starts)==1 or (starts[1]>30+J and starts[-1]<N-J)
    return [range(max(30,a-J),min(N,b+J)) for a,b in zip(starts,list(starts[1:])+[N])]
def per_code(starts,z,J):
    assert len(starts)==len(z) and all(a!=b for a,b in zip(z,z[1:]))
    active=defaultdict(set)
    for q,X in zip(z,support(starts,J)):active[q].update(X)
    return {q:(max(Y,key=lambda i:R[i][1]),min(Y,key=lambda i:R[i][2])) for q,Y in active.items()}
def fixed():
    report=[]
    for name,(starts,z) in cases.items():
        w=[]
        for i,b in enumerate(starts[1:]):
            a=max([k for k in range(30,b) if not fits(k,z[i+1])]+[29])
            c=min([k for k in range(b,N) if not fits(k,z[i])]+[N])
            w.append((b,b-a-1,c-b))
        J=min([s for b,a,c in w for s in (a,c)]+[(v-t-1)//2 for t,v in zip(starts[1:],starts[2:])]+[starts[1]-31,N-1-starts[-1]])
        a=per_code(starts,z,J)
        radius=min(min(q*D-R[i][1],R[j][2]-q*D) for q,(i,j) in a.items())
        assert radius>0
        print(name,'J=',J,'r lower=',radius/D,'cut distances',w)
        for t,h,j in w: report.append([name,t,t-h,t+j,h,j,J,radius/D])
    with (root/'timing.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow('run,t,codeStartMin,codeStartMax,advance,delay,J,rLower'.split(','));wr.writerows(report)
T={'A':(916,3105),'B':(3304,3105),'C':(1376,2217)}
def theorem():
    for name,(i,j) in T.items():
        print(name,'in',tuple(x/(2*D) for x in gap(i,j)),'U',i,'L',j)
    assert 0<gap(*T['A'])[1]<gap(*T['B'])[0]<gap(*T['B'])[1]<gap(*T['C'])[0]
    # At least five distinct cuts; all pairs listed low U first, high L second.
    for i,j in [(916,1438),(1842,1438),(1842,2217),(2482,2217),(3304,3893)]:
        assert gap(i,j)[1]<0
    # Three mutually disjoint requirements: 916, (1577 & 1664), 2217.
    # 2482 and 3304 must use the same bottom label as 916 in the 3-label case.
    for i,j in [(916,1577),(1664,2217),(2482,1577),(3304,1577),(1842,2080)]:
        assert gap(i,j)[1]<0
    # The upper limit from 2217 for the original eight-value dictionary.
    assert max(Q)==12837 and R[2217][0]>12836*D
    for e in (0,1):
        k,j,pairs=two_from_endpoints([x[e] for x in R.values()],[x[3-e] for x in R.values()])
        print('binary',k,j,[(a+30,b+30) for a,b in pairs])
        assert (k,j)==(5,43) and (1577-30,1664-30) in pairs
    # The selected lower and upper rows are exact extremizers, even after rounding.
    assert min(R,key=lambda k:R[k][2])==916 and max(R,key=lambda k:R[k][1])==2217
    # A formula for every r in [0,C). Each row is a construction up to but excluding its indicated radius.
    # letters are distinct centers, each set to midpoint of its joint physical support interval.
    certs=[
        (2,5,43,'A',[30,1027,1621,1961,2336,3688],'ababab'),
        (3,5,118,'A',[30,1102,1696,1961,2336,3423],'abacab'),
        (3,5,43,'B',[30,1027,1621,1961,2336,3688],'ababcb'),
        (4,5,118,'B',[30,1102,1696,1961,2336,3423],'abacdb'),
        (2,7,43,'C',[30,1027,1621,1961,2336,2900,3200,3688],'abababab'),
        (3,7,99,'C',[30,1102,1696,1961,2336,2900,3205,3423],'abacabab'),
        (3,6,43,'C',[30,1027,1621,1961,2336,3205,3688],'ababcab'),
        (4,6,99,'C',[30,1102,1696,1961,2336,3205,3423],'abacdab')]
    results=[]
    for d,h,J,cap,ts,z in certs:
        assert len(ts)==h+1 and len(set(z))==d
        groups=per_code(ts,z,J)
        for q,(j,i) in groups.items():
            Y=set().union(*(v for a,v in zip(z,support(ts,J)) if a==q))
            assert all(k==j or R[k][1]<R[j][0] for k in Y)
            assert all(k==i or R[k][2]>R[i][3] for k in Y)
            assert (i,j)==T[cap] or gap(i,j)[0]>gap(*T[cap])[1]
        mid={q:(R[j][1]+R[i][2])/(2*D) for q,(j,i) in groups.items()}
        print('D,K,J,r<',d,h,J,cap,'support rows',groups)
        for a,b,q in zip(ts,ts[1:]+[4000],z):
            j,i=groups[q]
            results.append([d,h,J,cap,a,b-1,q,j,i,mid[q],gap(i,j)[0]/(2*D)])
    with (root/'witnesses.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow('d,K,J,untilExclusive,start,last,label,maxLrow,minUrow,centerApprox,halfWidthLower'.split(','));wr.writerows(results)
    # Integer alternative: with 3 distinct codes and 118 jitter, U_916 - 12720 is the supremum
    # because a single integer must satisfy rows 916 and 3105 for K<=6.
    for ts,z,j in [([30,1099,1696,1961,2336,3423],[12720,12828,12720,12840,12720,12828],118),
                   ([30,1027,1621,1961,2336,3688],[12720,12840]*3,43)]:
        groups=per_code(ts,z,j)
        exact=R[916][2]-12720*D
        assert 12719*D-R[3105][0]<exact and 12721*D+exact>R[916][3]
        assert all((i==916 and q==12720) or R[i][2]-q*D>exact+1 for q,(k,i) in groups.items())
        assert all(q*D-R[k][1]>exact+1 for q,(k,i) in groups.items())
        print('integer witness',z,'J',j,'limiting row 916, r<',exact/D)
if __name__=='__main__':
    fixed();theorem();print('PASS')
