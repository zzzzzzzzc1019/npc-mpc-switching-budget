"""Independent checks on the derived D2 files. No MATLAB or third-party dependencies.
No raw i/V waveforms are public. D and RMSE are imported summary inputs.
"""
from fractions import Fraction as F
from pathlib import Path
from itertools import product,accumulate,combinations
from collections import defaultdict
from statistics import mean,stdev
import math,csv,gzip,sys
if not __debug__:raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parent
S=list(product((-1,0,1),repeat=3))
def read(name):
    with (gzip.open if name.endswith('.gz') else open)(root/name,'rt',encoding='ascii') as f:
        return list(csv.DictReader(f))
def step(old,new):
    d=[abs(i-j) for i,j in zip(S[old],S[new])]
    assert max(d)<=1
    return sum(d)
def windows(seq):
    z=[0,*accumulate(seq)]
    return [v-u for u,v in zip(z,z[2000:])]
def onset(bits):
    z=list(accumulate(bits))
    return next((i for i,u in enumerate(z) if u-(z[i-2000] if i>=2000 else 0)>1777),-1)
def first(x,y):
    return next((k for k,(a,b) in enumerate(zip(x,y)) if a!=b),-1)
def load():
    runs={int(r['id']):r for r in read('runs.csv')}; cmds={}; turns={}; pilots=defaultdict(list)
    ledger=read('ledger.csv')
    for a in read('actions.csv.gz'):
        j=int(a['id']);seq=[ord(c)-65 for c in a['actions']];start=int(a['initial'])
        assert len(seq)==4000 and 0<=start<27 and all(0<=i<27 for i in seq)
        cmds[j]=seq
        counts=[step(i,h) for i,h in zip([start]+seq,seq)]
        turns[j]=counts
        W=windows(counts);r=runs[j]
        assert max(W)==int(r['maxM']) and W.index(max(W))==int(r['windowStart'])
        peak=float(r['peakV']);k=int(r['firstLossK'])
        assert (max(W)<=1777 and peak<=8)==(r['validPass']=='1')==(k==-1)
        if peak<=8:assert k==onset(counts)
        elif onset(counts)!=-1:assert k<=onset(counts)
    assert set(runs)==set(cmds)=={int(a['ref']) for a in ledger}
    assert [int(r['id']) for r in ledger]==list(range(1,len(ledger)+1))
    for z in read('pilots.csv.gz'):
        j=int(z['id']);k=int(z['k']);assert len(pilots[j])==k
        ids=tuple(int(z[f'a{i}']) for i in range(4))
        f=tuple(F(float.fromhex(z[f'f{i}']))*6_000_000 for i in range(4))
        pilots[j].append((f,ids))
    return runs,ledger,cmds,turns,pilots
def choose(table,q):
    labels=[];costs=[]
    for f,a in table:
        s=min(range(4),key=lambda m:(f[m]+m*q,a[m]))
        labels.append(a[s]);costs.append(s)
    return labels,costs
def inverse(table):
    # Multiset of the actual order thresholds for the stored dyadic scores.
    events=[]
    for f,a in table:
        def cut(i,j):
            x=(f[i]-f[j])/(j-i)
            return math.ceil(x) if a[i]<a[j] else math.floor(x)+1
        events.append([max(0,min(max(cut(i,j) for j in range(r+1,4)) for i in range(r+1))) for r in range(3)])
    # Moving multiset, with clipping to the writable domain + overflow sentinel.
    from bisect import insort,bisect_left
    active=[];q=4000
    for k,e in enumerate(events):
        for x in e:insort(active,x)
        if k>=2000:
            for x in events[k-2000]:
                p=bisect_left(active,x);assert active[p]==x;active.pop(p)
        if k>=1999:
            assert len(active)==6000
            q=max(q,active[4222])
    return min(7801,q)
def gp(hist,runs):
    x=[int(r['code']) for r in hist]
    a=[runs[int(r['ref'])] for r in hist]
    y=[[float(r['rmseA']),int(r['maxM'])-1777,float(r['peakV'])-8] for r in a]
    feasible=[R for R,M,D in y if M<=0 and D<=0]
    mu=list(map(mean,zip(*y)))
    scales=[max(s,t) for s,t in zip(map(stdev,zip(*y)),(.001,1,.01))]
    K=lambda u,v:math.exp(-.5*((u-v)/950)**2)
    size=len(x);L=[[0.0]*size for _ in x]
    for i in range(size):
        for j in range(i+1):
            z=K(x[i],x[j])+1e-8*(i==j)-sum(L[i][k]*L[j][k] for k in range(j))
            L[i][j]=math.sqrt(z) if i==j else z/L[j][j]
    phi=lambda u:.5*math.erfc(-u/math.sqrt(2))
    def pred(q):
        a=[];w=[0.0]*size
        for i in range(size):
            a.append((K(x[i],q)-sum(L[i][j]*a[j] for j in range(i)))/L[i][i])
        for i in reversed(range(size)):
            w[i]=(a[i]-sum(L[j][i]*w[j] for j in range(i+1,size)))/L[i][i]
        sd=math.sqrt(max(1e-14,1-sum(t*t for t in a)))
        u=[mu[j]+sum(w[i]*(y[i][j]-mu[j]) for i in range(size)) for j in range(3)]
        utility=phi(-u[1]/(sd*scales[1]))*phi(-u[2]/(sd*scales[2]))
        if feasible:
            dif=min(feasible)-u[0];delta=sd*scales[0];z=dif/delta
            utility*=max(0,dif*phi(z)+delta*math.exp(-.5*z*z)/math.sqrt(2*math.pi))
        return utility,sd
    scores={q:pred(q) for q in range(4000,7801) if q not in x}
    j=int(max(a for a,b in scores.values())==0)
    return max(scores,key=lambda q:scores[q][j])
def audit():
    runs,ledger,cmds,turns,pilots=load()
    cuts={}
    for i,P in pilots.items():
        assert len(P)==4000 and choose(P,int(runs[i]['code']))==(cmds[i],turns[i])
        if runs[i]['arm']=='seed':cuts[i]=inverse(P)
    print('requests',len(ledger),'fresh simulations',len(runs),'seed cuts',cuts)
    for b in ('F1','F2'):
        rows=[r for r in ledger if r['block']==b]
        if not rows:continue
        results={}
        for arm in ('grid','bisect','M2','CEI'):
            hist=[];time=0;points=[]
            for r in rows:
                if r['arm'] not in ('seed',arm):continue
                q=int(r['code']);j=int(r['ref']);a=runs[j]
                assert int(a['code'])==q and a['block']==b and a['ell']==r['ell'] and a['lambda_v']==r['lambda_v']
                assert int(r['step'])==len(hist)+1
                if r['arm']=='seed':
                    assert q==[4000,5900,7800][len(hist)]
                else:
                    X=sorted((int(y['code']),int(runs[int(y['ref'])]['maxM'])) for y in hist)
                    assert q not in dict(X)
                    pairs=list(zip(X,X[1:]))
                    (l,_),(u,_)=max(pairs,key=lambda t:t[1][0]-t[0][0])
                    pick=(l+u)//2
                    if arm=='bisect':
                        pick=next(((l+u)//2 for (l,m),(u,n) in pairs if m>1777>=n and u>l+1),pick)
                    elif arm=='CEI':pick=gp(hist,runs)
                    elif arm=='M2':
                        seed=int(hist[len(hist)-3]['ref']);cut=cuts[seed]
                        uncertain=r['proposalRule']=='uncertain_grid'
                        if uncertain:
                            assert math.isnan(float(r['frozenCut']))
                        else:
                            assert int(r['frozenCut'])==cut
                        if cut<=7800 and not uncertain:
                            pick=min((x for x in range(4000,7801) if x not in dict(X)),key=lambda x:(abs(x-cut),x))
                            assert float(r['minGap'])>1e-12
                            assert r['proposalRule']==('M2' if q==cut else 'nearestUnused')
                        elif not uncertain:assert r['proposalRule']=='noCut_grid'
                        labels,counts=choose(pilots[seed],q)
                        k=first(cmds[seed],labels)
                        assert k==first(cmds[seed],cmds[j]) and (k==-1 or labels[k]==cmds[j][k])
                        pred=windows(counts);actual=windows(turns[j]);h=actual.index(max(actual))
                        differences=[x-y for x,y in zip(turns[j][h:h+2000],counts[h:h+2000])]
                        more=sum(max(0,x) for x in differences);less=sum(max(0,-x) for x in differences)
                        assert pred[h]+more-less==max(actual)
                        if q==cut:
                            assert max(pred)<=1777 and (q==4000 or max(windows(choose(pilots[seed],q-1)[1]))>1777)
                        print('M2',r['proposalRule'],b,seed,q,'frozen peak',max(pred),'actual start and balance',h,pred[h],more,less,max(actual),'k, count gap',k,first(counts,turns[j]))
                    assert q==pick,(arm,j,q,pick)
                hist.append(r)
                time+=float(r['proposalSeconds'])+float(a['trialSeconds'])
                points.append((time,(float(a['rmseA']),q) if a['validPass']=='1' else (math.inf,q)))
            results[arm]=points
        if len(rows)<15:
            print(b,'incomplete. No ranking.');continue
        # Retrospective negative control: any of the distinct widely spaced
        # queries could have used another's complete or failed-prefix result?
        jobs=[i for i,t in runs.items() if t['block']==b]
        assert len(jobs)==len({int(runs[j]['code']) for j in jobs})==14
        def need(j):
            k=int(runs[j]['firstLossK'])
            return 4000 if k<0 else k+1
        pairs=[(first(cmds[i],cmds[j]),min(need(i),need(j)),i,j) for i,j in combinations(jobs,2)]
        assert len(pairs)==91 and all(0<=k<n for k,n,i,j in pairs)
        print(b,'distinct pairs',len(pairs),'earliest/latest first difference',min(pairs),max(pairs),'exact reuse',0)
        limit=min(t[-1][0] for t in results.values())
        for arm,Z in results.items():
            assert len(Z)==6
            same=[p for t,p in Z if t<=limit]
            print(b,arm,'best',min(p for t,p in Z),'charge',round(Z[-1][0],3),'at',round(limit,3),len(same),min(same,default=None))
    for b in ('P1','P2'):
        rows=[r for r in ledger if r['block']==b]
        if len(rows)!=8:continue
        check=[r for r in read('timing_audit.csv') if r['block']==b];assert len(check)==4
        t,s=[sum(float(r['trialSeconds'])+float(r['proposalSeconds']) for r in rows if r['arm']==arm) for arm in ('brute','prune')]
        brute,prune=([r for r in rows if r['arm']==name] for name in ('brute','prune'))
        keys=[7054,7041,7057,7058] if b=='P1' else [7054,7039,7055,7056]
        assert all([int(r['code']) for r in arm]==keys for arm in (brute,prune))
        assert all(float(r['ell'])==(1 if b=='P1' else 1.292) and float(r['lambda_v'])==.9 for r in rows)
        initial={int(r['id']):int(r['initial']) for r in read('actions.csv.gz')}
        count=0
        for z,obs,req in zip(check,brute,prune):
            i,j=int(z['bruteID']),int(z['sourceID'])
            assert obs['code']==req['code']==z['code'] and obs['id']==obs['ref']==z['bruteID']
            assert req['ref']==z['sourceID'] and req['reason']==z['rule'] and initial[i]==initial[j]
            assert runs[j]['arm']=='prune' and runs[i]['arm']=='brute'
            for h,g in [(i,obs),(j,prune[0] if req['ref']!=req['id'] else req)]:
                assert all(runs[h][key]==g[key] for key in ('code','block','ell','lambda_v','id'))
            assert (z['verified']=='1')==all(z[key]=='1' for key in ('commandOK','gateOK','stateOK','verdictOK'))
            n=int(z['checkedSteps']);assert 0<n<=4000
            assert int(z['firstDiffK'])==first(cmds[i],cmds[j])
            assert cmds[i][:n]==cmds[j][:n] and turns[i][:n]==turns[j][:n]
            assert runs[i]['firstLossK']==runs[j]['firstLossK']
            if z['rule']=='prefixFail':assert int(runs[i]['firstLossK'])==n-1
            else:
                assert n==4000
                assert all(runs[i][key]==runs[j][key] for key in ('maxM','peakV','rmseA'))
            if z['rule'] in ('prefixFail','fullMatch'):
                assert req['ref']==prune[0]['id']!=req['id'] and float(req['minGap'])>1e-12
                count+=1
                ids,m=choose(pilots[j][:n],int(z['code']))
                assert ids==cmds[i][:n] and m==turns[i][:n]
            else:assert req['ref']==req['id'] and z['rule'] in ('run','fallback')
        verified=all(r['verified']=='1' for r in check)
        print(b,'observed calls',4,4-count,'seconds',t,s,'ratio',t/s if verified else 'no claim')
if __name__=='__main__':audit()
