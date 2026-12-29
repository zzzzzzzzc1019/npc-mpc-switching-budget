function [theta,ok,need,allWinners] = M2_quick(B,D,r)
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
    1747 7521 2213 888680 7166;
    1757 7140 2237 1110850 7678;
    1777 6339 2242 1333020 7678;
    1697 7422 2245 888680 7678;
    1730 7281 2280 999765 7678;
    1763 5788 2301 1777933 8531;
    1661 7904 2304 888680 8190;
    1695 7249 2307 1110850 8190;
    1676 7699 2307 999765 8190;
    1748 5843 2317 1555190 8702;
    1638 7425 2317 1110850 8702;
    1763 5595 2321 1776884 8531;
    1747 6659 2321 1333020 8190;
    1689 6530 2325 1333020 8702;
    1602 7982 2335 888680 8531;
    1612 7831 2387 999765 8702;
];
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
