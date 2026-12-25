# 研究札记 11 · 开关权重反求正确，为什么写回仍会超预算？

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [项目首页](../README.md) · [数学索引](../MATH.md) · [文献对照与贡献边界](comparison.md)

**M2 是本项目对原加权代价中开关权重的离线反求。** 固定中点权重，按原控制器的同分顺序，找出让所有旧状态窗口满足开通预算的最小可写权重。若由此改变了指令，写回后还要重新验证状态演化。

一个可复算的结果是，取 $v=0.8$，反复从同一 NPC 快照重新仿真并反求。每轮新建议在旧行上的开通峰值依次为 1777、1776、1777，下一轮实际降阶闭环峰值依次为 **1783、1782、1760**，然后重复。三条轨迹差压都小于 8 V。从指定权重邻域出发，任何不超过 $4\cdot10^{-7}$ 的正固定码步长都存在该三周期。它描述离线调参的循环。没有据此宣称整机运行时出现周期性失稳。

## 阅读顺序

1. [七步公式、同分端点、写回区间与相容预算](proof.md)。由每相门极计数算到整窗最小码，区分“得到最小权重”和“重现整条命令”。
2. [D2 整机九组记录和三组加权反求](records.md)。三条记录的实数边界都不能取等。给出实际首分歧预测，另有两次同开通数的单拍干预对照。
3. [格距区间上的周期反例与误差证明](cycles.md)。从[第 6 篇的公共快照](../note6/seed.json)重启，固定总压及基波幅值，逐拍更新电流、差压与锁存。含二周期、两组三周期和进入路径的计算证书。
4. [与现有研究逐项比较](comparison.md)。解析定权、线性惩罚和反馈数据变化都有先例。公开这些可查验的结果，不主张世界首创。

## 最短复算

仓库根目录下用 Python 3.10 或更高版本执行，保持断言开启。以下不需要 MATLAB、第三方库或私有原始波形。

~~~bash
python -B note11/frozen.py
python -B note11/edge_cases.py
python -B note11/certify.py --entry --cross
~~~

第一条从 [12000 行四类代价](frozen.csv)检查门限、三种码精度和首分歧。第二条用有理数检查 14976 个单拍配置、69072 处实数比较和 63175 个三拍重叠窗预算实例。第三条用两种数值程序复核 28 条降阶闭环轨迹。有限枚举用于查错，一般命题见证明。另附 [derive.py](derive.py) 说明私有 W 组如何生成派生表。

## English summary

We invert the linear switching penalty of a three-level NPC controller for every overlapping window of a frozen record. Three ordered cuts per decision retain the controller's tie rule. We characterize which integer budgets make the smallest feasible code reproduce the reference command word. A reset-and-refit experiment then exhibits persistent two- and three-cycles under grid refinement. The cycles concern offline refitting on a deterministic reduced model. Full-model simulation summaries and frozen score tables are separate evidence. No hardware, next-window or universal optimality claim is made.
