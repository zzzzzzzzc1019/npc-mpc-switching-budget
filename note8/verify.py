"""Independent word automaton and a direct adversarial simulator. Python >= 3.10."""
from csv import DictReader
from itertools import product
from pathlib import Path
from math import inf
import sys
if not __debug__:
    raise RuntimeError("Run without -O")
here = Path(__file__).resolve().parent

def local(X, q, J, independent=True):
    assert len(X)==len(q) and all(1<<a & x for x,a in zip(X,q))
    return [(i, min(2 if independent else 2*J,
                 (X[i-1]&X[i]&~((1<<a)|(1<<b))).bit_count()))
            for i,(a,b) in enumerate(zip(q,q[1:]),1) if a!=b]

def solve(X,J,independent=True):
    """Scan nominal positions. Each state stores (current symbol, capped age).
    Ages are necessary for independent jitter only. Start/end guard bands
    enforce nonempty first and last segments in every realization."""
    d=max(X).bit_length()
    n=len(X)
    stay=2*J+1 if independent else 1
    F={}
    for i in range(n):
        allowed=-1
        for x in X[max(0,i-J):min(n,i+J+1)]:
            allowed &= x
        alphabet=[a for a in range(d) if allowed & (1<<a)]
        if not i:
            F={(a,stay):() for a in alphabet}
            continue
        G={}
        for (a,age),cuts in F.items():
            for b in alphabet:
                if a==b:
                    key=(a,min(stay,age+1))
                    value=cuts
                elif age==stay and J<i<n-J:
                    key=(b,1)
                    value=cuts+(i,)
                else: continue
                if key not in G or (len(value),value)<(len(G[key]),G[key]):
                    G[key]=value
        F=G
        if not F: return inf,()
    cuts=min(F.values(),key=lambda t:(len(t),t))
    return len(cuts),cuts

def direct(X,d,J,independent):
    """No expansion, spacing test or window formula. Move every actual cut."""
    best=inf
    for word in product(range(d), repeat=len(X)):
        cuts=[i for i in range(1,len(word)) if word[i]!=word[i-1]]
        if len(cuts)>=best: continue
        letters=[word[0]]+[word[i] for i in cuts]
        shifts=range(-J,J+1)
        scenarios=product(shifts,repeat=len(cuts)) if independent else ((e,)*len(cuts) for e in shifts)
        for eps in scenarios:
            t=[0]+[i+e for i,e in zip(cuts,eps)]+[len(X)]
            if any(i>=j for i,j in zip(t,t[1:])):break
            if not all(X[k] & (1<<a) for a,i,j in zip(letters,t,t[1:]) for k in range(i,j)):break
        else: best=len(cuts)
    return best

def best_local(X):
    """Lexicographic minimum of (updates, local surcharge) over nominal paths."""
    def letters(mask):
        return [i for i in range(mask.bit_length()) if mask&(1<<i)]
    F={v:(0,0,()) for v in letters(X[0])}
    for i in range(1,len(X)):
        G={}
        for b in letters(X[i]):
            candidates=[]
            for a,(count,extra,t) in F.items():
                c=min(2,(X[i-1]&X[i]&~((1<<a)|(1<<b))).bit_count())
                candidates.append((count+1,extra+c,t+(i,)) if a!=b else (count,extra,t))
            G[b]=min(candidates)
        F=G
    return min(F.values())

def record(X,codes,starts,word):
    starts=starts+[30+len(X)]
    q=[codes.index(a) for a,i,j in zip(word,starts,starts[1:]) for _ in range(i,j)]
    k=solve(X,0)[0]
    assert k==len(word)-1
    cap=[(p+30,c) for p,c in local(X,q,1)]
    W=k+sum(c for p,c in cap)
    r,extra,t=best_local(X)
    print('Best local bound over minimum-change nominal tables, cuts',r+extra,tuple(i+30 for i in t))
    assert k==r and r+extra<=W
    # In these fixtures, a conflicting pair at separation <= 110 exists.
    lo,hi=0,110
    assert solve(X,hi)[0]==inf
    while hi-lo>1:
        mid=(hi+lo)//2
        if solve(X,mid)[0]<inf:lo=mid
        else:hi=mid
    print('K0, local contributions, local/global upper bounds:',k,cap,W,k*min(len(codes)-1,3))
    cutoffs=[]
    for j in range(lo+1):
        m,t=solve(X,j)
        assert k<=m<=r+extra
        if not cutoffs or m!=cutoffs[-1][1]:
            cutoffs.append((j,m))
    print('independent (first J, updates):',cutoffs,'first infeasible J',hi)
    print('last witness cuts',tuple(u+30 for u in solve(X,lo)[1]))
    return k,W,r+extra,cutoffs,hi

def main():
    import random
    rng=random.Random(8071)
    for _ in range(120):
        d=rng.randrange(2,4)
        X=[rng.randrange(1,1<<d) for _ in range(rng.randrange(2,7))]
        for J in (0,1,2):
            for ind in (True,False):
                assert direct(X,d,J,ind)==solve(X,J,ind)[0]
    print('Direct word/offset checks: 720 passed, seed 8071')
    X=[]
    with (here/'D3.csv').open() as f:
        for r in DictReader(f):
            assert int(r['first'])==30+len(X)
            X.extend([int(r['mask'])]*(int(r['last'])+1-int(r['first'])))
    assert len(X)==3970 and all(1<=x<=7 for x in X)
    print('D, three fixed codes')
    assert record(X,[12807,12717.75,12763],[30,1348,1585],[12807,12717.75,12763])==(2,3,3,[(0,2),(31,3)],54)
    if len(sys.argv)>1:
        for idx,codes,cuts in [(1,[12837,12715,12820,12770],[30,587,698,1283]),
                               (2,[12837,12715,12820,12770,12761],[30,587,698,1283,1745])]:
            with (Path(sys.argv[1])/f'word{idx}.csv').open() as f:
                rows=list(DictReader(f))
            assert [int(r['j']) for r in rows]==list(range(30,4000))
            scale=50000*(1<<137)
            X=[sum(1<<i for i,a in enumerate(codes) if int(r['L'])<=scale*a<int(r['U'])) for r in rows]
            print('Note 7 inner masks',idx,codes)
            assert not (X[526-30]&X[587-30])
            answer=record(X,codes,cuts,codes)
            assert answer==[(3,5,4,[(0,3)],31),(4,9,6,[(0,4)],31)][idx-1]
    print('PASS')
if __name__=='__main__':main()
