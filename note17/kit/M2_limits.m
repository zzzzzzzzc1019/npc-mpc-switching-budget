function result = M2_limits(B, D, Rlim, mode, limits)
% M2_LIMITS  离线查询固定权重。仅读取本目录的 CSV，不调用 Simulink。
% out=M2_limits(1777,8);                      % D2 42 对的整机快照
% out=M2_limits(1700,7,2.30,'axis13');       % 降阶 13 条中点权重切片
% out=M2_limits(1777,8,Inf,'axis1');         % 固定 v = 0.888680
% out=M2_limits(1777,7.5,Inf,'red');         % 降阶 17999 对
% out=M2_limits(1777,7.5,Inf,'full37');      % 含旧批次的敏感性对照
% lim=struct('single_kHz',7.40,'thd40_pct',0.8,'pf_min',0.999);
% out=M2_limits(1777,8,Inf,'full24',lim);     % 可只写其中一项
% out=M2_limits(1777,8,Inf,'h8',struct('max_ierr_A',7.0));
% out=M2_limits(1777,8,Inf,'full51',struct('cap_nom_V',21)); % 单电容相对 9 kV 的最大偏差
% out=M2_limits(1777,8,2.20,'axis13'); disp(out.ranges)
% out=M2_limits(1777,8,2.285272062241,'front6001'); % 6001 工况，指定性能范围
% disp(out.trialPairs)                         % 随要求换算的首批试算权重，不是合格保证
% 附加项仅对整机集合有效。full37、full64 含早期补充批次。
% 数值判据使用 pV、pA 的上下界。D2 整机按已记录的仿真数值判断。
if nargin<1,B=1777;end
if nargin<2,D=8;end
if nargin<3 || isempty(Rlim),Rlim=Inf;end
if nargin<4,mode='h8';end
if nargin<5,limits=struct;end
assert(isstruct(limits)&&isscalar(limits),'limits 必须是标量结构体。');
extra=fieldnames(limits); eligible=true;
if ~isempty(extra)
    assert(any(strcmpi(mode,{'h8','full24','full51','full37','full64'})),'需要含门极和电流记录的整机表。');
end
validateattributes(B,{'numeric'},{'scalar','nonnegative','finite','integer','real'});
validateattributes(D,{'numeric'},{'scalar','nonnegative','finite','real'});
validateattributes(Rlim,{'numeric'},{'scalar','nonnegative','nonnan','real'});
B=double(B); D=double(D); Rlim=double(Rlim);
mode=validatestring(mode,{'h8','axis1','axis13','full24','full37','full51','full64','red','front6001'});
base=fileparts(mfilename('fullpath'));
if startsWith(mode,'axis')
    assert(B<=2160 && D<=10,'切片只覆盖 B<=2160 且 D<=10 V。');
    T=readmatrix(fullfile(base,'axis.csv'),'NumHeaderLines',1);
    if strcmp(mode,'axis1'),T=T(T(:,1)==888680,:);end
    T=[T(:,1:3),3*ones(size(T,1),1),T(:,4:end)];
elseif strcmp(mode,'front6001')
    assert(B<=1780 && D<=8.03 && Rlim<=2.285272062241, ...
        'front6001 要求 B<=1780，D<=8.03，且必须指定 Rlim<=2.285272062241。');
    T=readmatrix(fullfile(base,'profile.csv'),'NumHeaderLines',1);
    assert(all(T(:,4)==6001),'电感工况数异常。');
    T(:,4)=3; % 与下方已完成标记统一
elseif strcmp(mode,'red')
    T=readmatrix(fullfile(base,'design.csv'),'NumHeaderLines',1);
else
    F=readtable(fullfile(base,'observed_limits.csv'),'TextType','string');
    switch mode
        case 'h8', F=F(F.grid42==1,:);
        case 'full24', F=F(F.HFG24==1,:);
        case 'full37', F=F(F.HFG24==1|F.collection=="supplement",:);
        case 'full51', F=F(F.collection=="D2",:);
    end
    for k=1:numel(extra)
        key=extra{k};val=limits.(key);
        validateattributes(val,{'numeric'},{'scalar','finite','real','nonnegative'});
        val=double(val);
        switch key
            case 'single_kHz'
                eligible=eligible & F.peak_turns<=floor(20*val);
            case 'pf_min'
                assert(val<=1,'pf_min 的范围为 [0,1]。');
                eligible=eligible & F.pf>=val;
            case {'thd40_pct','max_ierr_A','ripple_bus_V','max_out_err_V','cap_nom_V'}
                eligible=eligible & F.(key)<=val;
            otherwise
                error('未知的附加指标 %s',key);
        end
    end
    T=[F.v6,F.code,F.code,F.n,F.maxM,floor(F.peakV*1e12),ceil(F.peakV*1e12), ...
       floor(F.rmseA*1e12),ceil(F.rmseA*1e12)];
end
assert(~isempty(T) && size(T,2)==9 && all(isfinite(T),'all'));
v=T(:,1);lo=T(:,2);hi=T(:,3);done=T(:,4)==3;M=T(:,5);
dl=T(:,6);du=T(:,7);rl=T(:,8);ru=T(:,9);
width=hi-lo+1;d=floor(D*1e12);r=floor(Rlim*1e12);
yes=eligible & done & M<=B & du<=d & ru<=r;
maybe=eligible & M<=B & dl<=d & rl<=r;
% 只量取已经满足所有输入要求的完整整机记录。上下端一般由不同候选得到。
resultMetrics=table();
if exist('F','var') && any(yes)
    names={'maxM','peakV','rmseA','single_kHz','thd40_pct','pf','max_ierr_A','ripple_bus_V','max_out_err_V','cap_nom_V'};
    val=F{yes,names};
    [mn,imin]=min(val,[],1); [mx,imax]=max(val,[],1);
    l=find(yes); pick=imin(:);pick(6)=imax(6); pos=l(pick);
    resultMetrics=table(string(names(:)),mn(:),mx(:),v(pos)/1e6,lo(pos)/1e6, ...
        'VariableNames',{'metric','observedMin','observedMax','v_at_preferred_end','w_at_preferred_end'});
end
U=min([Inf;ru(yes)]);
suspect=maybe & ~yes & rl<=U;
idx=yes & rl<=U;
result=struct('mode',mode,'budget',B,'Dlim',D,'Rlim',Rlim,'nPass',sum(width(yes)), ...
    'nUndecided',sum(width(maybe & ~yes)),'nPotentialRivals',sum(width(suspect)), ...
    'J_lower_A',min([Inf;rl(maybe)])/1e12,'J_upper_A',U/1e12, ...
    'smallestObservedB',min([Inf;M(eligible&done&du<=d&ru<=r)]), ...
    'smallestObservedD_V',min([Inf;du(eligible&done&M<=B&ru<=r)])/1e12);
result.observed=resultMetrics;
result.competitors=sortrows(table(v(idx)/1e6,lo(idx)/1e6,hi(idx)/1e6,M(idx),du(idx)/1e12,ru(idx)/1e12, ...
    'VariableNames',{'lambda_v','lambda_sw_from','lambda_sw_to','maxM','D_upper_V','R_upper_A'}), ...
    {'R_upper_A','maxM','D_upper_V','lambda_v','lambda_sw_from'});
% 在固定电流门槛和附加要求下，另问开通和压差能同时收紧百分之几。
% 仅提供读数，实际改值要用新的整数 B、D 重新查询。
result.reserve=[];
if any(yes) && B>0 && D>0
    pos=find(yes);
    a=max(M(pos)/B,du(pos)/(1e12*D));
    [~,ix]=sortrows([a,T(pos,[9 5 7 1 2])],[1 2 3 4 5 6]); t=pos(ix(1));
    bound=min(max(M(maybe)/B,dl(maybe)/(1e12*D)));
    result.reserve=struct('pctObserved',100*max(0,1-a(ix(1))), ...
          'pctUpper',100*max(0,1-bound),'lambda_v',v(t)/1e6, ...
          'lambda_sw_from',lo(t)/1e6,'lambda_sw_to',hi(t)/1e6, ...
          'M',M(t),'D_upper_V',du(t)/1e12,'R_upper_A',ru(t)/1e12);
end
% 保持首行参数仍为最优之一的充分范围。每次只变一项，其他要求不变。
result.keep=[];
if any(yes)
    pos=find(yes);
    [~,ix]=sortrows(T(pos,[9 5 7 1 2]),[1 2 3 4 5]); t=pos(ix(1));
    rival=eligible & rl<ru(t); rival(t)=false;
    if strcmp(mode,'axis13') && v(t)==800000 && lo(t)>=6792 && hi(t)<=6804
        rival(v==800000 & lo>=6792 & hi<=6804)=false;
    elseif startsWith(mode,'axis') && v(t)==888680 && lo(t)>=6859 && hi(t)<=6860
        rival(v==888680 & lo>=6859 & hi<=6860)=false;
    elseif strcmp(mode,'front6001') && v(t)==888680 && lo(t)>=6991 && hi(t)<=6992
        rival(v==888680 & lo>=6991 & hi<=6992)=false;
    end
    Bcap=6000; Dcap=Inf;
    if startsWith(mode,'axis'), Bcap=2160; Dcap=10; end
    if strcmp(mode,'front6001'), Bcap=1780; Dcap=8.03; end
    lastB=min([Bcap;M(rival & dl<=d)-1]);
    startD=du(t)/1e12; stopD=min([Inf;dl(rival & M<=B)])/1e12;
    result.keep=struct('Bmin',M(t),'Bmax',lastB,'Dmin',startD, ...
          'DupperExclusive',stopD,'DcapInclusive',Dcap,'certifiedHere',B<=lastB && D<stopD);
end
% 仅合并连续整数码；不填补空档，不插值，合并段内性能允许不同。
Z=sortrows([v(yes),lo(yes),hi(yes)],[1 2 3]);
if ~isempty(Z)
    head=[true;diff(Z(:,1))~=0 | Z(2:end,2)~=Z(1:end-1,3)+1];
    tail=[head(2:end);true];
    Z=[Z(head,1:2),Z(tail,3)];
end
assert(sum(Z(:,3)-Z(:,2)+1)==result.nPass);
result.ranges=array2table(Z/1e6,'VariableNames',{'lambda_v','lambda_sw_from','lambda_sw_to'});
% 物理必要条件仅针对规定的低电感降阶方程，禁止用于整机删点。
if startsWith(mode,'axis') || strcmp(mode,'red') || strcmp(mode,'front6001')
    Z=readtable(fullfile(base,'lower_coeffs.csv'),'TextType','string');
    result.physicalLowerApprox_A=max([0;sqrt(max(0,Z.intercept-B*Z.per_turn))-D*sqrt(Z.d_squared)]);
end
if strcmp(mode,'axis13') && isfile(fullfile(base,'certified.csv'))
    A=readtable(fullfile(base,'certified.csv'),'TextType','string');
    A=A(A.B==B & A.D==D,:);
    A.lambda_v=A.v6/1e6; A.lambda_sw=A.q/1e6;
    A.worst_upper_A=A.Rhi_pA/1e12; A.meetsR=double(A.Rhi_pA<=r);
    A.meetsR(A.Rlo_pA<=r & r<A.Rhi_pA)=NaN;
    result.gridAudit=A;
    if ~isempty(A)
        fprintf('不同工况网格各自的最优代表。并列码 q_ranges 以百万分之一为单位。\n');
        disp(A(:,{'n_ell','lambda_v','lambda_sw','q_ranges','worst_upper_A','meetsR'}));
    end
end
if B>0 && D>0
    a2=(2/3)*(9000/1378)^2;
    result.trialOnly=round([2*a2/(D*D),.42*6*a2/10000*(1777/B)],6);
    [cm,cv]=ndgrid([.36,.39,.42,.45,.48,.51]*(1777/2000),[1.5,2,2.25,2.5,3,3.5,4]);
    trial=round([cv(:)*a2/(D*D),6*cm(:)*a2*2000/(10000*B)],6);
    result.trialPairs=array2table(unique(trial,'rows','stable'), ...
        'VariableNames',{'lambda_v','lambda_sw'});
else
    result.trialOnly=[]; result.trialPairs=table();
end
fprintf('%s | 合格码 %d，未决 %d，仍影响排名的未决码 %d\n', ...
        mode,result.nPass,result.nUndecided,result.nPotentialRivals);
if ~any(yes),fprintf('本表未找到合格记录，不能据此宣布物理无解。\n');
else,disp(result.competitors);end
if any(suspect),fprintf('存在未决竞争者，暂不能判定整张表的最优值。\n');end
fprintf('固定 D 和 R 时最小已见预算 %.0f 次，固定 B 和 R 时最小已见压差 %.9g V。\n', ...
    result.smallestObservedB,result.smallestObservedD_V);
end
