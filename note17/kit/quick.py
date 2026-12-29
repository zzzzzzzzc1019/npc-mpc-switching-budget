"""Generate a standalone finite D2 decision table and recheck the entire B,D grid without MATLAB."""
import math, json, csv, re
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import numpy as np
if not __debug__:raise RuntimeError('do not turn off validation')
here=Path(__file__).resolve().parent
def read(name):
    with (here/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write(name,values):
    with (here/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]));w.writeheader();w.writerows(values)
def code(v):return math.ceil(F(v)*1000)
def labels(t):return [int(t['maxM']),code(t['peakV']),code(t['rmseA']),int(t['v6']),int(t['code'])]
def build():
    catalog=[r for r in read('full.csv') if r['collection']=='D2']
    assert len(catalog)==51
    eligible=[r for r in catalog if int(r['maxM'])<=1777 and F(r['peakV'])<=8]
    assert all(int(t['n'])==3 for t in eligible)
    eligible.sort(key=lambda r:(F(r['rmseA']),int(r['v6']),int(r['code'])))
    ties=[]
    for a,b in zip(eligible,eligible[1:]):
        if a['rmseA']==b['rmseA']:
            assert a['maxM']==b['maxM'] and a['peakV']==b['peakV']
            ties.append([labels(a)[3:],labels(b)[3:]])
        else:assert F(b['rmseA'])-F(a['rmseA'])>F('1e-9')
    assert ties==[[[1776884,8531],[1777360,8531]]]
    # Ceil in milliunits is exact for the declared inputs. Check no numerical near-ties to these thresholds.
    assert all(abs(1000*F(t[k])-round(1000*F(t[k])))>F('1e-7') for t in eligible for k in ('rmseA','peakV'))
    keep=[]
    for t in eligible:
        b,d,*_=labels(t)
        if not any(labels(x)[0]<=b and labels(x)[1]<=d for x in keep):
            keep.append(t)
    matlab="""function [theta,ok,need,allWinners] = M2_quick(B,D,r)
% M2_QUICK  离线选择，按原 D2 三工况全 51 对记录的实际最坏 RMSE 升序。
% [theta,ok,need]=M2_quick(1777,7,2.25)
% 仅适用于整数预算 0..1777，压差 0..8 V，D 和 r 分辨率 0.001 V、0.001 A。
% theta=[lambda_v,lambda_sw]。need=[所需开通次数,所需压差限值 V,所需 RMSE 限值 A]。
% 两个实数限值向上取整到毫单位。ok=false 时结果为空，不能用来写控制器。
% 若表内三个最坏指标完全相等，theta 返回较小权重代表，allWinners 返回全部并列。
% 仅限该表和定义的三个工况。改变其他指标时请用完整的 M2_limits。
if nargin<3 || isempty(r),r=Inf;end
validateattributes(B,{'numeric'},{'scalar','integer','nonnegative','real','finite','<=',1777});
validateattributes(D,{'numeric'},{'scalar','nonnegative','real','finite','<=',8});
validateattributes(r,{'numeric'},{'scalar','nonnegative','real','nonnan'});
B=double(B); D=double(D); r=double(r);
assert(D==round(1000*D)/1000 && (isinf(r)||r==round(1000*r)/1000), ...
       '限值需要精确到毫单位。更细的值请用 M2_limits。');
% 最小 B，最小 D (mV)，最小 r (mA)，两个权重乘一百万
A=[
"""
    matlab+=''.join('    '+' '.join(map(str,labels(t)))+';\n' for t in keep)
    matlab+="""];
i=find(A(:,1)<=B & A(:,2)<=round(1000*D) & A(:,3)<=round(1000*r),1,'first');
ok=~isempty(i); theta=[]; need=[]; allWinners=[];
if ok
    theta=A(i,4:5)/1e6;
    need=[A(i,1),A(i,2:3)/1000];
    allWinners=theta;
    if A(i,4)==1776884 && A(i,5)==8531
        allWinners=[theta;1777360/1e6,8531/1e6];
    end
end
end
"""
    (here/'M2_quick.m').write_text(matlab,encoding='utf-8')
    parsed=[list(map(int,row.strip().split())) for row in (here/'M2_quick.m').read_text(encoding='utf-8').split('A=[\n')[1].split('];')[0].split(';') if row.strip()]
    assert parsed==[labels(t) for t in keep]
    # Independent check. Long table uses actual floating-point observations, sorted by measured R.
    # Its monotone 2D prefix minimum covers all 1778 x 8001 points without a simulation.
    ids={(int(x['v6']),int(x['code'])):z for z,x in enumerate(eligible)}
    brute=np.full((1778,8001),255,np.uint8)
    for t in catalog:
        m=int(t['maxM'])
        f=float(t['peakV'])
        if m>1777 or f>8:continue
        d=next(j for j in range(max(0,int(f*1000)-1),8001) if j/1000>=f)
        h=ids[int(t['v6']),int(t['code'])]
        brute[m,d]=min(h,int(brute[m,d]))
    np.minimum.accumulate(brute,axis=0,out=brute)
    np.minimum.accumulate(brute,axis=1,out=brute)
    short=np.full_like(brute,255)
    for m,d,r,p,q in parsed[::-1]:
        hit=ids[p,q]
        assert (r-1)/1000<float(eligible[hit]['rmseA'])<=r/1000
        short[m:,d:]=hit
    assert np.array_equal(brute,short)
    count=np.bincount(short.reshape(-1),minlength=256)
    out=[]
    for x,t in zip(parsed,keep):
        m,d,r,p,q=x
        assert short[m,d]==ids[p,q]
        out.append(dict(B_min=m,D_min_mV=d,R_min_mA=r,v6=p,code=q,actual_D_V=t['peakV'],
                        actual_R_A=t['rmseA'],points_won=int(count[ids[p,q]]),
                        tied_v6=1777360 if (p,q)==(1776884,8531) else ''))
    assert sum(x['points_won'] for x in out)+count[255]==short.size
    write('quick.csv',out)
    print(dict(eligible=len(eligible),retained=len(keep),gridSize=short.size,has_witness=int(short.size-count[255]),no_witness=int(count[255])))
    for b,d,r in [(1777,8000,2250),(1777,7000,2250),(1776,7000,2250),(1776,7000,5000),(1700,8000,2250),(1777,7500,2250)]:
        first=next((z for z in parsed if z[0]<=b and z[1]<=d and z[2]<=r),None)
        print(b,d,r,first)
    return out
if __name__=='__main__':build()
