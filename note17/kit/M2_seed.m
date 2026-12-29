function out=M2_seed(spec)
% M2_SEED  只把设计要求换成 M2 试算权重。无文件依赖，不运行仿真。
% a=M2_seed(struct('B',1777,'D',8))
% b=M2_seed(struct('avg_Hz',7400,'half_V',4,'device_Hz',7400))
% c=M2_seed(struct('avg_Hz',7200,'half_V',3.5,'L_H',0.014,'Ts_s',1e-5))
% 适用原三相三电平 NPC 的电流平方项、压差平方项和 m/6 开通项。
% avg_Hz 为每窗总开通数折算的单管平均上限。device_Hz 另限每只开关。
% half_V 是每只电容相对瞬时半母线的偏差上限，不能用相对 9 kV 的限差代替。
% 显式给出 B、D 时若另有换算限制，取严格的那个。改变电路必须重算闭环。
assert(nargin==1 && isstruct(spec) && isscalar(spec),'请传入单个设计要求结构体。')
p=struct('N',2000,'Ts_s',1e-5,'L_H',0.01378,'Vdc_V',18000,'Ib_A',100,'Vb_V',100, ...
    'cv',2,'cm',0.37317,'B',Inf,'D',Inf,'avg_Hz',Inf,'device_Hz',Inf,'half_V',Inf);
keys=fieldnames(spec);
for k=1:numel(keys)
    name=keys{k};
    assert(isfield(p,name),'未识别输入项 %s',name)
    val=spec.(name);
    validateattributes(val,{'numeric'},{'scalar','real','finite','nonnegative'})
    p.(name)=double(val);
end
validateattributes(p.N,{'double'},{'integer','positive'})
if isfinite(p.B),validateattributes(p.B,{'double'},{'integer'});end
assert(min([p.Ts_s,p.L_H,p.Vdc_V,p.Ib_A,p.Vb_V])>0,'电路与归一化基准须为正。')
W=p.N*p.Ts_s;
b=floor(W*p.device_Hz);
B=min([p.B,floor(12*W*p.avg_Hz),12*b]);
D=min(p.D,2*p.half_V);
assert(isfinite(B)&&isfinite(D),'须给出预算或频率上限，以及压差或半母线偏差上限。')
S=(2/3)*(p.Ts_s*p.Vdc_V/(2*p.L_H))^2;
out=struct('B',B,'D',D,'each_turns',b,'S_A2',S,'window_s',W,'raw',[],'trialOnly',[]);
if B==0 || D==0
    warning('零限值不能作除数，请直接进行原硬约束筛选。')
    return
end
out.raw=[p.cv*S*(p.Vb_V/p.Ib_A)^2/D^2,6*p.cm*S*p.N/(p.Ib_A^2*B)];
assert(all(isfinite(out.raw)),'缩放溢出，请核对输入单位。')
out.trialOnly=round(out.raw,6);
% 若 each_turns 有限，必须另用每管门极核对。B 只限制总次数。
% out.trialOnly 只可作为初始搜索点，不能代替闭环合格性检验。
end
