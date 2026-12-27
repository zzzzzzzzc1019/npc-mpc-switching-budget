"""Exact selection on the common 5 x 7 D2 experiment, using published decimals."""
from decimal import Decimal as D
from itertools import combinations
from transfer_check import read,yes
arms=('P01','P02','P03','P04','P05')
tests=('T1','T2minus','T2plus','T2_1290','T2_1292','T4lag','T5high')
X={(r['arm'],r['scenario']):r for r in read('D2') if r['arm'] in arms and r['scenario'] in tests}
W={w['id']:w for w in read('windows')}
assert len(X)==35 and all(yes(r['conditionOK']) for r in X.values())
def measures(a,t):
    r=X[a,t];w=W[r['source']]
    x,y=D(w['firstM']),D(w['lastM'])
    return (D(r['maxM']),D(r['peakV']),D(r['rmseA']),max(x,y),(x+y)/2)
def maxima(T):
    return {a:tuple(map(max,zip(*(measures(a,t) for t in T)))) for a in arms}
def selection(Z,B=1777,V=8,col=0):
    good={a for a,r in Z.items() if r[col]<=B and r[1]<=V}
    val=min((Z[a][2] for a in good),default=D('Infinity'))
    return good,val,{a for a in good if Z[a][2]==val}
def main():
    raw=read('D2')
    assert len([r for r in raw if r['arm'] in arms and r['scenario'] in tests])==35
    Z=maxima(tests)
    for a in arms:print(a,*Z[a])
    complete=selection(Z)
    assert complete==({'P05'},D('2.24697668643604'),{'P05'})
    assert selection(Z,col=3)[0::2]==({'P03','P05'},{'P03'})
    assert selection(Z,col=4)[0::2]==({'P03','P04','P05'},{'P03'})
    assert selection(maxima(tests[:3]))[2]=={'P03'}
    # Exact integer thresholds. The feasibility set is unchanged between two successive thresholds.
    assert Z['P03'][0]==1778 and Z['P04'][0]==1800 and Z['P05'][0]==1764
    assert Z['P03'][2]<Z['P05'][2]<Z['P04'][2]
    assert all((Z[a][1]>8)==(a in arms[:2]) for a in arms)
    assert selection(Z,1763)[0]==set()
    assert selection(Z,1764)[2]=={'P05'} and selection(Z,1778)[2]=={'P03'}
    assert selection(Z,1800)[2]=={'P03'}
    out={'fixed':[],'all B':[],'all triples':[],'identity':[]}
    n=0
    for size in range(1,8):
        for T in combinations(tests,size):
            n+=1
            Y=maxima(T)
            if selection(Y)==complete:out['fixed'].append(T)
            if selection(Y)[2]==complete[2]:out['identity'].append(T)
            cuts={0}|{int(r[0]) for z in [Y,Z] for r in z.values()}
            if all(selection(Y,b)==selection(Z,b) for b in cuts):out['all B'].append(T)
            if all(Z[a][:3]==Y[a][:3] for a in arms):out['all triples'].append(T)
    assert n==127
    for name,T in out.items():
        print(name,len(T),'minimum',[s for s in T if len(s)==len(T[0])])
    fixed=('T2minus','T2_1292')
    allB=('T2minus','T2_1290','T2_1292')
    for name,expected in [('fixed',fixed),('all B',allB),('all triples',allB+('T4lag',)),('identity',('T2_1292',))]:
        T=out[name]
        assert [s for s in T if len(s)==len(T[0])]==[expected]
        assert all((t in T)==(set(expected)<=set(t)) for size in range(1,8) for t in combinations(tests,size))
    assert selection(maxima(('T2_1292',)))[1]<complete[1]
    print('Extra A and % from P03 to P05:',Z['P05'][2]-Z['P03'][2],100*(Z['P05'][2]/Z['P03'][2]-1))
if __name__=='__main__':main()
