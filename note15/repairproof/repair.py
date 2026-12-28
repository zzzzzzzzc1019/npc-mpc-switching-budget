"""Prove a contiguous switching-weight exclusion at fixed v=1.063 and all covered integer codes.
Only the snapshot + directed controller from ../confirm/dualcheck.py are inputs.
"""
from pathlib import Path
from fractions import Fraction as F
import sys,csv,json
sys.dont_write_bytecode=True
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parent/'confirm'))
import dualcheck as d
if not __debug__:raise SystemExit('Assertions required.')
T=10**12
V0=1063000
DM=1000
# Witness points used to discover the command labels. Acceptance never uses
# the floating-point search, pre-existing failure table, or dense-grid outputs.
pairs=[(129627,7328),(129323,7342),(128410,7356),(129434,7368),
       (127427,7390),(129652,7396),(127422,7405)]
def fmt(t,n):
    return f'{t//(10**n)}.{t%(10**n):0{n}d}'
def prefix(e5,q):
    assert 70000<=e5<=130000
    x,h,s=d.x0,d.h0,d.s0
    total=[0]
    for u in d.snap['on']:total.append(total[-1]+u)
    assert len(total)==31
    lo,hi=0,30000*T
    active=[]
    lrec=rrec=None
    reference=d.center(1063000,q)
    assert reference==(1000,1063,1000*q)
    e4=F(e5,10)
    for k,(e,ne,r) in enumerate(d.sources(),30):
        row=d.cells(x,h,s,e,ne,r)
        a,m,_,I,_,Z=d.select(row,reference)
        for j,n,L,_,z,_ in row:
            if j==a:continue
            # For every Q in [lo,hi] with real q' = Q/T, a lower bound
            # on 600*1000*SS*(J_j-J_a) is base + slope*Q/T.
            base=(L-I)*1000+(z-Z)*1063
            slope=(n-m)*1000
            assert base+q*slope>0,(e5,q,k,a,j)
            if 1000*(base+slope*(7324 if slope>=0 else 7411))<=DM*abs(z-Z):
                active.append((base*1000,z-Z,slope*1000))
            if slope>0:
                cut=(-base*T)//slope+1
                if cut>lo:lo=cut;lrec=(k,a,j)
            elif slope<0:
                cut=(base*T-1)//(-slope)
                if cut<hi:hi=cut;rrec=(k,a,j)
        assert lo<=q*T<=hi
        total.append(total[-1]+m//d.SS)
        if k>=1999 and total[-1]-total[k-1999]>1777:
            assert lrec is not None and rrec is not None
            return [e5,q,lo,hi,k-1999,k,total[-1]-total[k-1999],*lrec,*rrec],active
        x,h=d.step(x,h,s,e,e4);s=a
    raise AssertionError((e5,q,'no failed complete window'))
def chain(groups,delta):
    assert abs(delta)<=DM
    edges=[]
    for rows in groups:
        lo,hi=7324*T,7411*T
        for b,m,s in rows:
            a=b+m*delta
            if s>0:lo=max(lo,(-a*T)//s+1)
            elif s<0:hi=min(hi,(a*T-1)//(-s))
            elif a<=0:return None
        if lo>hi:return None
        edges.append((lo,hi))
    if edges[0][0]>7324*T or edges[-1][1]<7411*T:return None
    knots=[7324*T]
    for (l,r),(u,w) in zip(edges,edges[1:]):
        if max(l,u)>min(r,w):return None
        knots.append((max(l,u)+min(r,w))//2)
    knots.append(7411*T)
    for w,a,b in zip(edges,knots,knots[1:]):assert w[0]<=min(a,b)<=max(a,b)<=w[1]
    return knots
def sides(ledger,groups):
    cols=[]
    for sign in [-1,1]:
        i,j=0,DM+1
        while j-i>1:
            a=(i+j)//2
            if chain(groups,a*sign) is None:j=a
            else:i=a
        z=chain(groups,i*sign)
        assert z and all(x<y for x,y in zip(z,z[1:]))
        cols.append((V0+i*sign,z))
    with (folder/'rectangle.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow('e5 v6_left q_left_lo q_left_hi v6_right q_right_lo q_right_hi'.split())
        for j,rec in enumerate(ledger):
            row=[rec[0]]
            for v6,z in cols:row.extend([v6,fmt(z[j],12),fmt(z[j+1],12)])
            w.writerow(row)
    return [p[0] for p in cols]
def main():
    ledger=[]
    groups=[]
    for e,q in pairs:
        row,active=prefix(e,q);ledger.append(row);groups.append(active)
        print(row,flush=True)
    assert ledger==sorted(ledger,key=lambda row:row[2])
    assert all(a[3]>=b[2] and a[3]<b[3] for a,b in zip(ledger,ledger[1:]))
    left,right=ledger[0][2],ledger[-1][3]
    assert left<=7324*T and 7411*T<=right<7412*T
    assert left<7368*T<right and 7368*T-left>right-7368*T
    with (folder/'intervals.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow('e5 seed_q q_lo q_hi first_k last_k window_M lo_k lo_winner lo_competitor hi_k hi_winner hi_competitor'.split())
        for row in ledger:
            w.writerow(row[:2]+[fmt(x,12) for x in row[2:4]]+row[4:])
    with (folder/'codes.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow('q e5 first_k last_k window_M'.split())
        for q in range(7324,7412):
            t=next(r for r in ledger if r[2]<=q*T<=r[3])
            assert t[6]>1777
            w.writerow([q,t[0],*t[4:7]])
    span=sides(ledger,groups)
    data={'v6':1063000,'weight_lower_closed':fmt(left,18),'weight_upper_closed':fmt(right,18),
          'first_integer':-(-left//T),'last_integer':right//T,'target_codes':88,
          'witnesses':len(ledger),'target_perturbation_lower_q':fmt(right-7368*T,12),
          'prefix_decisions':sum(row[5]-29 for row in ledger),
          'rectangle_v6':span,'rectangle_q':[7324,7411],
          'rectangle_integer_pairs':(span[1]-span[0]+1)*88}
    report=json.dumps(data,indent=2);print(report)
    (folder/'exclusion.json').write_text(report+'\n',encoding='utf8')
if __name__=='__main__':main()
