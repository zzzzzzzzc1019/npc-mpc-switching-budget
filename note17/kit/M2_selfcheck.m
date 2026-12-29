function ok=M2_selfcheck()
% 仅检查查询工具及其 CSV。不调用 Simulink。
t0=M2_seed(struct('B',1777,'D',8));
assert(isequal(round(t0.trialOnly*1e6),[888680 7166]) && abs(t0.S_A2-28.43775607146)<1e-9)
t1=M2_seed(struct('avg_Hz',7400,'device_Hz',7400,'half_V',4));
assert(t1.B==1776 && t1.D==8 && t1.each_turns==148)
t2=M2_seed(struct('B',1777,'D',8,'L_H',0.02756));
assert(all(abs(t2.raw*4-t0.raw)<1e-12))
a=M2_limits(1777,8,Inf,'full24');
assert(a.nPass==17 && a.nUndecided==0 && a.nPotentialRivals==0)
assert(height(a.observed)==10 && a.observed.observedMax(4)==7.7)
caps=M2_limits(1777,8,Inf,'full51',struct('cap_nom_V',21));
assert(caps.nPass==6 && round(caps.competitors.lambda_v(1)*1e6)==1110850)
assert(a.keep.certifiedHere && a.keep.Bmin==1747 && a.keep.Bmax==1951)
assert(height(a.trialPairs)==42 && isequal(round(1e6*a.trialOnly),[888680 7166]))
b=M2_limits(1777,8,Inf,'full24',struct('single_kHz',7.4));
assert(b.nPass==7 && round(b.competitors.lambda_sw_from(1)*1e6)==7678)
g=M2_limits(1777,8,2.25,'full24');
assert(g.reserve.M==1697 && abs(g.reserve.pctObserved-8000/1777)<1e-10)
c=M2_limits(1777,8,2.20,'axis13');
assert(c.nPass==100 && height(c.ranges)==12 && height(c.gridAudit)==3)
assert(sum(c.gridAudit.meetsR==1)==1)
d=M2_limits(1777,8,2.285272062241,'front6001');
assert(d.nPass==1 && d.keep.certifiedHere && d.keep.Bmin==1774 && d.keep.Bmax==1779)
e=M2_limits(1780,8,2.285272062241,'front6001');
assert(e.nPass==4 && height(e.competitors)==2)
f=M2_limits(1777,8,Inf,'red');
assert(f.nPass==5332 && round(f.competitors.lambda_v(1)*1e6)==599859)
[t,k,n]=M2_quick(1777,7,2.25);
assert(k && isequal(round(t*1e6),[1333020,7678]) && n(1)==1777)
[t,k]=M2_quick(1776,7,2.25);
assert(~k && isempty(t))
[t,k]=M2_quick(1776,7);
assert(k && isequal(round(t*1e6),[1777933,8531]))
disp('M2 离线权重查询检查通过。')
ok=true;
end
