"""Consistency checks on derived summaries, not a replacement for the original MAT audit."""
from pathlib import Path
from collections import Counter
import csv
if not __debug__:raise RuntimeError('Assertions required')
base=Path(__file__).resolve().parent
def read(name):
    with (base/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def yes(x):return str(x).lower() in ('true','1')
def counts(rows):
    return (len(rows),sum(yes(z['sameK']) for z in rows),sum(yes(z['sameAction']) for z in rows),
            sum(float(z['preMaxA'])==float(z['preMaxV'])==0 for z in rows),
            sum(int(z['frozenM'])==int(z['closedM']) for z in rows),
            sum(yes(z['predictOK']) and not yes(z['closedOK']) for z in rows),
            sum(not yes(z['predictOK']) and yes(z['closedOK']) for z in rows))
def check():
    by={r['source']:r for r in read('D2')}
    windows={r['id']:r for r in read('windows')}
    frozen={r['source']:r for r in read('frozen')}
    assert len(windows)==len(by)==55 and set(windows)==set(by)
    assert set(frozen)=={f'S{i:02}' for i in range(1,53)}
    for id,r in by.items():
        m=int(r['maxM']);v=float(r['peakV'])
        ok=m<=1777 and v<=8
        assert ok==yes(r['hardOK'])
        assert (ok and yes(r['conditionOK']))==yes(r['validPass'])
        assert abs(float(r['lambda_v'])*100-round(float(r['lambda_v'])*100))<1e-8
        w=windows[id]
        assert m==int(w['maxM']) and abs(float(w['peakV'])-v)<1e-8
        assert int(w['nFail'])==int(r['overBudget'])
        assert int(w['firstM'])+int(w['peakDrift'])==m
        assert int(w['incoming'])-int(w['outgoing'])==int(w['peakDrift'])
        assert int(w['firstMaxStart'])==int(r['windowStart'])
        assert int(w['firstM'])+int(w['lastM'])==round(480*float(r['avgKHz']))
        bad=[]
        for item in w['failingStarts'].split('|'):
            if not item:continue
            nums=list(map(int,item.split('-')))
            bad.extend(range(nums[0],nums[-1]+1))
        assert len(bad)==len(set(bad))==int(w['nFail']) and all(0<=s<=2000 for s in bad)
        if id in frozen:
            f=frozen[id]
            q=int(r['code'])
            assert int(f['maxM'])==m and q==int(f['q']) and int(f['prefixLo'])<=q<=int(f['prefixHi'])
            assert (q>=int(f['frozenMin']))==(m<=1777)
            assert int(f['firstLossK'])==int(r['firstLossK']) and yes(f['failed'])!=ok
    static=[r for r in by.values() if r['redPass']!='']
    assert len(static)==39
    for r in static:
        assert (int(r['redM'])<=1777 and float(r['redPeakV'])<=8)==yes(r['redPass'])
        assert (yes(r['conditionOK']) and yes(r['redPass']) and not yes(r['hardOK']))==yes(r['falsePass'])
        assert (yes(r['conditionOK']) and not yes(r['redPass']) and yes(r['hardOK']))==yes(r['falseReject'])
    for key in ('falsePass','falseReject'):
        print(key,[r['source'] for r in static if yes(r[key])])
    assert {r['source'] for r in static if yes(r['falsePass'])}==set('S01 S02 S06 S07 S19 S22 S24'.split())
    assert not any(yes(r['falseReject']) for r in static)
    assert sum(yes(r['validPass']) for r in by.values() if r['source'].startswith('S'))==33
    assert all(yes(r['conditionOK']) for r in by.values())
    assert {w['id'] for w in windows.values() if yes(w['alignedMiss'])}=={'S23'}
    assert {w['id'] for w in windows.values() if yes(w['meanMiss'])}==set('S19 S23 S24 S47 S48'.split())
    for key in ('meanMiss','alignedMiss'):
        print(key,[x for x,w in windows.items() if yes(w[key])])
    for arm in ('P01','P02','P03','P04','P05','grid','bisect','M2best','M02'):
        rows=[r for r in by.values() if r['arm']==arm]
        print(arm,len(rows),'fail',[r['source'] for r in rows if not yes(r['validPass'])])
    d=read('directed')
    assert len(d)==248==len({(r['src'],r['dst']) for r in d})
    for t in d:
        a,b=by[t['src']],by[t['dst']]
        assert a!=b and a['scenario']==b['scenario']==t['block'] and a['ell']==b['ell']
        assert int(a['code'])==int(t['q0']) and int(b['code'])==int(t['q1'])
        assert round(100*float(a['lambda_v']))==int(t['v0']) and round(100*float(b['lambda_v']))==int(t['v1'])
        assert yes(a['conditionOK']) and yes(b['conditionOK'])
        assert int(a['maxM'])==int(t['srcM']) and int(b['maxM'])==int(t['closedM'])
        assert (int(t['frozenM'])<=1777)==yes(t['predictOK'])
        assert (int(t['closedM'])<=1777)==yes(t['closedOK'])
        assert (t['kFrozen']==t['kClosed'])==yes(t['sameK'])
        if t['v0']==t['v1'] and t['src'] in frozen:
            assert (int(t['q1'])>=int(frozen[t['src']]['frozenMin']))==yes(t['predictOK'])
    print('n, same k, same transition, equal inputs, exact M, false pass, false rejection')
    print('all',counts(d))
    assert counts(d)==(248,248,248,248,1,20,25)
    assert counts([s for s in d if s['v0']==s['v1']])==(36,36,36,36,0,0,2)
    assert min(int(r['kClosed']) for r in d)==3 and max(int(r['kClosed']) for r in d)==1014
    assert max(abs(int(r['closedM'])-int(r['frozenM'])) for r in d)==122
    print('q only',counts([s for s in d if s['v0']==s['v1']]))
    for block in dict.fromkeys(s['block'] for s in d):
        print(block,counts([s for s in d if s['block']==block]))
    pairs=read('pairs')
    assert len(pairs)==3
    for p in pairs:
        assert yes(p['ready'])
        assert yes(p['preMatch']) and yes(p['pairedOK']) and int(p['stepOnsetK'])==2000
        h=windows['S'+p['holdID']];s=windows['S'+p['stepID']]
        assert int(s['lastM'])-int(h['lastM'])==int(p['deltaPostM'])
        if not yes(p['pairedOK']):
            assert p['deltaPostM'].lower() in ('','nan')
        print(p['arm'],'preMatch',p['preMatch'],'paired',p['pairedOK'],'change',p['deltaPostM'])
    print('PASS derived tables only')
if __name__=='__main__':check()
