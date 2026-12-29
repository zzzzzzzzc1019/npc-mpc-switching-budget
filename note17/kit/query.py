"""M2 finite-catalogue query. Python 3.9 or newer, standard library only.
Examples:
    python query.py 1777 8 --mode full24 --device-khz 7.4
    python query.py 1777 8 2.25 --mode axis13
"""
from pathlib import Path
from fractions import Fraction as F
import csv, math, json, argparse
ROOT=Path(__file__).resolve().parent
P=10**12
def rows(name):
    with (ROOT/name).open('r',encoding='utf-8-sig') as f:
        yield from csv.DictReader(f)

def scale(b,d,cv=F(2),cw=F(42,100)):
    if b<=0 or d<=0:return None
    a=F(2,3)*F(9000,1378)**2
    return [round(10**6*cv*a/d**2)/1e6,round(10**6*cw*6*a*1777/(10000*b))/1e6]
def trials(b,d):
    if b<=0 or d<=0:return []
    return [list(t) for t in dict.fromkeys(tuple(scale(b,d,F(x,4),F(y,100)))
            for x in (6,8,9,10,12,14,16) for y in (36,39,42,45,48,51))]

def physics(b,d,r):
    floors=[];impossible=False;lo=0
    for z in rows('lower_coeffs.csv'):
        a,c,t=[F(z[k]) for k in ('a_exact','b_exact','c_exact')]
        x=max(0,a-c*b)
        y=d*d*t
        floors.append((math.isqrt(x.numerator*P**2//x.denominator)-
                       math.isqrt(y.numerator*P**2//y.denominator)-1)/P)
        if r is not None:
            def exclude(m):
                u=a-c*m-y-r*r
                return u>0 and u*u>4*r*r*y
            impossible|=exclude(b)
            if exclude(6000):
                lo=6001
            elif lo<=6000 and exclude(lo):
                l,h=lo,6000
                while h>l+1:
                    mid=(l+h)//2
                    if exclude(mid):l=mid
                    else:h=mid
                lo=h
    return dict(model_lower_A=max(0,*floors),target_excluded=(impossible if r is not None else None),
                necessary_B=(lo if lo<=6000 else 'above 6000') if r is not None else None)
def source(name,extra):
    if name.startswith('axis'):
        path='axis_single.csv' if name=='axis1' and not (ROOT/'axis.csv').exists() else 'axis.csv'
        for x in rows(path):
            v,a,b,m,l,h,e,f=map(int,x.values())
            if name=='axis13' or v==888680:
                yield (v,a,b,3,m,l,h,e,f)
    elif name=='front6001':
        for x in rows('profile.csv'):
            v,a,b,count,m,l,h,e,f=map(int,x.values())
            if count!=6001:raise ValueError('wrong grid size')
            yield (v,a,b,3,m,l,h,e,f)
    elif name=='red':
        for x in rows('design.csv'):yield tuple(map(int,x.values()))
    else:
        for z in rows('observed_limits.csv' if extra else 'full.csv'):
            if name=='full24' and z['HFG24']=='0':continue
            if name=='h8' and z['grid42']=='0':continue
            if name=='full37' and z['HFG24']=='0' and z['collection']!='supplement':continue
            if name=='full51' and z['collection']!='D2':continue
            if any((F(z[key])<v if key=='pf' else F(z[key])>v) for key,v in extra.items()):continue
            d=F(z['peakV'])*P;r=F(z['rmseA'])*P
            yield (int(z['v6']),int(z['code']),int(z['code']),int(z['n']),int(z['maxM']),math.floor(d),math.ceil(d),math.floor(r),math.ceil(r))
def keep_bounds(name,b,dlim,best,extra):
    """Sufficient bounds, one change at a time. Preserve membership, allow ties."""
    upper,m0,d0,p,a,h=best
    b0=d1=None
    for v,l,z,n,m,dl,du,rl,ru in source(name,extra):
        if (v,l,z)==(p,a,h) or rl>=upper:continue
        # Only remove ties for which the common worst-case commands have been proved.
        if (name=='axis13' and v==p==800000 and 6792<=a<=h<=6804 and 6792<=l<=z<=6804
            or name in ('axis1','axis13') and v==p==888680 and 6859<=a<=h<=6860 and 6859<=l<=z<=6860
            or name=='front6001' and v==p==888680 and 6991<=a<=h<=6992 and 6991<=l<=z<=6992):continue
        if dl<=dlim:b0=m if b0 is None else min(b0,m)
        if m<=b:d1=dl if d1 is None else min(d1,dl)
    bmax=6000 if b0 is None else min(6000,b0-1)
    dcap=8030000000000 if name=='front6001' else 10*P if name.startswith('axis') else None
    if name.startswith('axis'):bmax=min(bmax,2160)
    if name=='front6001':bmax=min(bmax,1780)
    return dict(B_range_inclusive_at_fixed_D=([m0,bmax] if m0<=bmax else None),
        D_min_inclusive_at_fixed_B=d0/P,
        D_upper_exclusive_at_fixed_B=None if d1 is None else d1/P,
        D_catalogue_cap_inclusive=None if dcap is None else dcap/P,
        certified_at_query=bool(m0<=b<=bmax and (d1 is None or d1>dlim)))
def solve(B=1777,Dmax='8',Rmax=None,name='h8',*,ranges=False,keep=False,**extra):
    b=B;d=F(str(Dmax));r=None if Rmax is None else F(str(Rmax))
    if name not in ('full24','h8','full37','full51','full64','red','axis1','axis13','front6001'):
        raise ValueError('unsupported mode')
    if not isinstance(b,int) or b<0 or d<0 or r is not None and r<0:raise ValueError('invalid limits')
    if name.startswith('axis') and (b>2160 or d>10):raise ValueError('axis requires B<=2160 and D<=10')
    if name=='front6001' and (b>1780 or d>F('8.03') or r is None or r>F('2.285272062241')):
        raise ValueError('front6001 requires B<=1780, D<=8.03, and an explicit R<=2.285272062241')
    if extra and name in ('axis1','axis13','red','front6001'):raise ValueError('extra metrics require D2 data')
    if set(extra)-{'single_kHz','thd40_pct','pf','max_ierr_A','ripple_bus_V','max_out_err_V','cap_nom_V'}:
        raise ValueError('unknown criterion')
    extra={k:F(str(v)) for k,v in extra.items()}
    if any(v<0 for v in extra.values()) or extra.get('pf',0)>1:raise ValueError('invalid extra metric')
    if 'single_kHz' in extra:extra['peak_turns']=math.floor(20*extra.pop('single_kHz'))
    Dlim=math.floor(P*d);Rlim=10**30 if r is None else math.floor(P*r)
    pass_count=unsettled=0;Bmin=Dmin=None;best=None;upper=10**30;lower=10**30
    rivals=[];segments=[];accepted=set()
    d2=name in ('full24','full37','full51','full64','h8')
    # Maximum shared proportional tightening of B and D at fixed R and extras.
    # Compare integers, since these two fractions have a common denominator.
    common=b*P*d.numerator
    db=P*d.numerator; dv=b*d.denominator
    reserve_best=None; reserve_upper=None
    for v,a,h,n,m,dl,du,rl,ru in source(name,extra):
        if n==3 and ru<=Rlim:
            if du<=Dlim:Bmin=min(m,Bmin) if Bmin is not None else m
            if m<=b:Dmin=min(du,Dmin) if Dmin is not None else du
        if m>b or dl>Dlim or rl>Rlim:continue
        width=h-a+1
        lower=min(lower,rl)
        if common:
            possible=min((b-m)*db,common-dl*dv)
            if reserve_upper is None or possible>reserve_upper:reserve_upper=possible
        ok=n==3 and du<=Dlim and ru<=Rlim
        if ok:
            pass_count+=width
            if d2:accepted.add((v,a))
            if ranges:segments.append((v,a,h))
            idx=(ru,m,du,v,a,h)
            if best is None or idx<best:best=idx;upper=ru
            if common:
                certain=min((b-m)*db,common-du*dv)
                pick=(-certain,idx)
                if reserve_best is None or pick<reserve_best:reserve_best=pick
        else:unsettled+=width
        if rl<=upper:rivals.append((rl,width,ok,v,a,h))
    threats=sum(w for low,w,ok,*_ in rivals if not ok and low<=upper)
    contenders=[[v/1e6,a/1e6,h/1e6] for low,w,ok,v,a,h in rivals if ok and low<=upper]
    res=dict(mode=name,B=b,D_V=float(d),R_max_A=(float(r) if r is not None else None),
             seed_only=scale(b,d),pass_codes=pass_count,undecided=unsettled,unresolved_rivals=threats,
             min_witness_B=Bmin,min_witness_D_V=Dmin/P if Dmin is not None else None,
             best_observed=None,best_lower_A=lower/P if lower<10**30 else None,
             complete_contenders_v_wlo_whi=contenders)
    if best:
        ru,m,du,v,a,h=best
        res['best_observed']=dict(lambda_v=v/1e6,lambda_sw_from=a/1e6,lambda_sw_to=h/1e6,M=m,D_hi_V=du/P,R_hi_A=ru/P)
        if keep:res['keep_one_change_only']=keep_bounds(name,b,Dlim,best,extra)
    res['joint_tightening']=None
    if d2:
        measured=[z for z in rows('observed_limits.csv') if (int(z['v6']),int(z['code'])) in accepted]
        if len(measured)!=pass_count or any(int(z['n'])!=3 for z in measured):
            raise ValueError('inconsistent D2 tables')
        res['observed']={}
        if measured:
            for col in ('maxM','peakV','rmseA','single_kHz','thd40_pct','pf','max_ierr_A','ripple_bus_V','max_out_err_V','cap_nom_V'):
                lo=min(measured,key=lambda z:F(z[col]))
                hi=max(measured,key=lambda z:F(z[col]))
                z=hi if col=='pf' else lo
                res['observed'][col]=dict(min=float(lo[col]),max=float(hi[col]),
                      at_preferred_end=[int(z['v6'])/1e6,int(z['code'])/1e6])
    if reserve_best:
        neg,(ru,m,du,v,a,h)=reserve_best
        assert 0<=-neg<=reserve_upper<=common
        res['joint_tightening']=dict(pct_observed=-100*neg/common,pct_upper=100*reserve_upper/common,
               guaranteed_fraction=str(F(-neg,common)),lambda_v=v/1e6,lambda_sw_from=a/1e6,
               lambda_sw_to=h/1e6,M=m,D_hi_V=du/P,R_hi_A=ru/P)
    if ranges:
        merged=[]
        for v,a,h in sorted(segments):
            if merged and merged[-1][0]==v and merged[-1][2]+1==a:
                merged[-1][2]=h
            else:merged.append([v,a,h])
        if sum(h-a+1 for v,a,h in merged)!=pass_count:raise ValueError('invalid range union')
        res['ranges_v_wlo_whi']=[[v/1e6,a/1e6,h/1e6] for v,a,h in merged]
    if name in ('red','axis1','axis13','front6001'):res.update(physics(b,d,r))
    if name=='axis13' and (ROOT/'certified.csv').exists():
        res['fixed_grid_optima_before_R_filter']=[dict(n=int(x['n_ell']),lambda_v=int(x['v6'])/1e6,
           q_ranges_in_millionths=x['q_ranges'],R_hi_A=int(x['Rhi_pA'])/P,
           passes_R=(True if r is None or int(x['Rhi_pA'])<=Rlim else
                     False if int(x['Rlo_pA'])>Rlim else None)) for x in rows('certified.csv')
           if b==int(x['B']) and d==F(x['D'])]
    return res
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('B',type=int,nargs='?',default=1777);a.add_argument('D',nargs='?',default='8');a.add_argument('R',nargs='?',default=None)
    a.add_argument('--mode',default='h8')
    a.add_argument('--ranges',action='store_true',help='include all confirmed intervals of integer codes')
    a.add_argument('--trials',action='store_true',help='return the 42 initial proposals as well')
    a.add_argument('--keep',action='store_true',help='sufficient limits keeping the representative optimal, one limit at a time')
    a.add_argument('--cap-nom',dest='cap_nom_V',help='max allowed deviation of either capacitor from fixed 9 kV, in V')
    for flag,key in (('--device-khz','single_kHz'),('--thd40','thd40_pct'),('--pf','pf'),('--peak-error','max_ierr_A'),('--bus','ripple_bus_V'),('--output','max_out_err_V')):a.add_argument(flag,dest=key)
    opt=vars(a.parse_args())
    b,d,r,mode,seed=opt.pop('B'),opt.pop('D'),opt.pop('R'),opt.pop('mode'),opt.pop('trials')
    obj=solve(b,d,r,mode,**{k:v for k,v in opt.items() if v is not None})
    if seed:obj['trial_pairs_only']=trials(b,F(d))
    print(json.dumps(obj,indent=2))
