"""Independent point checks with note 6's decimal enclosures, pole equations and gates.
First run verify7.py to produce the two action sequences. No note 7 model imports."""
import sys,csv
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'note6'))
from verify import read,rotate,step,opts,mag,total,diff,times,scale,add,enclose,F,S
u=10000*S//2**23
assert u*2**23==10000*S
def check(n,r):
    with (base/'generated'/('word%d.csv'%n)).open() as f:
        word=[int(row['t']) for row in csv.DictReader(f)]
    assert len(word)==3970
    i,d,s,e,ref,V,ms,peak=read()
    gain=enclose(1/r)
    peak=max(peak,mag(step(i,d,s,e,V,gain)[1]))
    ms=list(ms);ss=[];forced={}
    for j,t in enumerate(word,30):
        ne=rotate(e);ref=rotate(ref);target=rotate(ref)
        ii,dd=step(i,d,s,e,V)
        W={}
        for a,m in opts[s]:
            # All legal zero vectors have equal scores in the exact centered model.
            if a in (0,13,26) and any((q,b)<(m,a) for b,q in opts[s] if b in (0,13,26)):continue
            x,y=step(ii,dd,a,ne,V)
            errors=[diff(v,w) for v,w in zip(x,target)]
            lo,hi=add(total(times(err,err) for err in errors),scale(times(y,y),2,5))
            W[a]=m,lo,hi
        m,l,h=W[t]
        eps=12837 if j<587 else 12715 if j<698 else 12820 if j<1283 else 12770 if n==1 or j<3680 else 12761
        mn=min(a for k,a,b in W.values());mx=min(b for k,a,b in W.values())
        assert h<=mn+eps*u
        assert all(a>mx+eps*u for k,a,b in W.values() if k<m)
        assert all(a>h for z,(k,a,b) in W.items() if k==m and z!=t)
        if j in (1744,3680):
            forced[j]=(l-mx,min((b for k,a,b in W.values() if k<m),default=mx+10000*S)-mn)
        i,d=step(i,d,s,e,V,gain)
        act,Y=step(i,d,t,ne,V,gain)
        peak=max(peak,mag(Y));ms.append(m)
        if j>=2000:
            err=[diff(x,y) for x,y in zip(act,target)]
            ss.extend(times(x,x) for x in err)
        s=t;e=ne
    assert peak<=8*S and len(ss)==6000
    assert sum(ms)==(3092 if n==1 else 3100)
    assert max(sum(ms[j:j+2000]) for j in range(2001))==1569
    l,h=total(ss)
    if n==1:assert h<6000*S*F('2.347553')**2
    else:assert l>6000*S*F('2.360769')**2
    print(n,str(r),peak/S,(h/(6000*S))**0.5)
    return forced[1744][0],forced[3680][1]
if __name__=='__main__':
    ratios=list(map(F,['.7','.70000130','.700002']))
    for r in ratios:check(1,r)
    B=[check(2,r) for r in ratios]
    assert 12762*u<B[1][0]<B[1][1]<12763*u
    assert B[0][1]<B[2][0]
    assert B[0][1]<=F('12762.25')*u and B[2][0]>F('12762.75')*u
    print('six point replays and three distinct quarter-grid classes verified')
