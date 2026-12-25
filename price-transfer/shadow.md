# MATLAB 旁路检查示例

[控制实验与验收](control.md) · [已执行的 Python 模型](dispatch.py)

这段 MATLAB 函数仅用于读取现有候选表、输出诊断建议。**未运行 MATLAB，未连接门极。** 现有控制器、锁存、候选过滤和保护逻辑都保持原样。第一次测试只检查判据是否触发以及预计选哪条指令。改变动作后的性能需要另起闭环，不能由旁路记录直接得到。

## 输入与输出

- 每个决策一次调用。`id` 是合法命令的零基编号列，`m` 是对应开通数 0 至 3。若日志给的是 12 路门极翻转次数，只有逐相相邻且无额外门极边沿时才能除以 2。
- `F` 是与命令一一对应的 $I+vD$，已经按控制器基准归一化，尚未叠加开关项。`w` 是原开关权重，**不预除以 6**。
- `idW` 为控制器原始胜者。`used` 为本次试验是否已记录过第一次事件。`margin` 为同一归一化量纲的保守数值保护带，不能为负。理论复算取零，有限精度用实测误差确定。
- `hit` 仅供记录。`idE` 输出建议的候选编号，等于 −1 时没有建议。`epsTry` 是建议的相对容差。`lo,hi` 给出容差区间。`valid` 表示通过了输入和原 W 动作的一致性核查。

~~~matlab
function [hit,idE,epsTry,lo,hi,valid] = npc_shadow(id,m,F,w,idW,used,margin)
hit = false;
idE = -1;
epsTry = NaN;
lo = NaN;
hi = NaN;
valid = false;
id = double(id(:));
m = double(m(:));
F = double(F(:));
if isempty(F) || numel(id) ~= numel(F) || numel(m) ~= numel(F)
    return
end
if ~isscalar(w) || ~isfinite(w) || w <= 0 || ...
   ~isscalar(margin) || ~isfinite(margin) || margin < 0
    return
end
if ~isscalar(idW) || ~isscalar(used) || ~ismember(used,[0 1]) || ...
   any(~isfinite(F)) || any(F < 0) || any(~ismember(m,0:3)) || ...
   any(~ismember(id,0:26)) || numel(unique(id)) ~= numel(id)
    return
end
if sum(m == 0) ~= 1 || ~any(m == 1) || ~any(id == idW)
    return
end
p = double(w)/6;
J = F + m*p;
t = find(id == idW,1);
if any(~isfinite(J)) || any(J(id ~= idW) <= J(t)+margin)
    return
end
valid = true;
if used || m(t) ~= 2 || any(F(id ~= idW) <= F(t)+margin)
    return
end
one = find(m == 1);
[~,idx] = min(F(one));
u = one(idx);
if any(F(m == 1 & id ~= id(u)) <= F(u)+margin)
    return
end
lo = F(u)-F(t);
hi = F(m == 0)-F(t);
if (2*p + margin < lo) && (lo + 2*margin < hi) && (hi + margin < 3*p)
    epsTry = lo + 0.5*(hi-lo);
    if lo < epsTry && epsTry < hi
        hit = true;
        idE = id(u);
    end
end
end
~~~

在完整试验起始时设置 `used=false`。每调用一次后记录 `used = used || hit`。跨越两个工频周期不要自动重新置零，本次比较的总干预机会只有一次。MATLAB 数组位置从 1 开始，命令 ID 和本报告的时间编号从 0 开始。此处按标称仿真采用双精度列向量，没有进行代码生成或实时耗时测试。

## 可手算的单元测试

抽取第 184 拍三条相关动作，代价统一减去基础最小值。以下仅验证代数判据，完整的 18 条候选与后续反馈已由 [pulse.py](pulse.py) 独立检查。

~~~matlab
id = [10; 19; 20];
m  = [0; 1; 2];
F  = [0.002134614094734; 0.001726749219582; 0];
[hit,idE,epsTry,lo,hi,valid] = npc_shadow(id,m,F, ...
    0.004780821655,20,false,0);
assert(valid && hit && idE == 19)
assert(lo < epsTry && epsTry < hi)
assert(abs(epsTry - 0.001930681657158) < 1e-14)
~~~

若程序只保存了已选动作，没有保存同拍候选代价，需要先从同一状态重算候选。不能把下一拍实测电流当成本拍所有备选动作的预测值。原 W 赢家与旁路重算不一致时先检查归一化、两步预测、开通计数和同分裁决。
