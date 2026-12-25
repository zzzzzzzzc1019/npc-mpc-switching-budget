# 札记 10　给定更新预算，控制器还缺几个容差码？

**Minimum dictionary augmentation for interval-constrained NPC command replay**

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [数学总索引](../MATH.md) · [证明](proof.md) · [数据与工程边界](evidence.md) · [查新对照](comparison.md) · [复核程序](verify.py)

如果给定一条希望复现的开关指令序列，控制器只能写入少量固定容差，写入又有时间和幅值误差，最少需要增加多少种新码？每个新增名义码只计一次，可以跨段复用。参数更新数、码的种类数和功率器件开通数分别统计。

## 可核对的主要结果

- **一般模型。** 对每拍是一条整数区间的请求，固定切点可用区间刺穿。至多一次更新可由前后缀交集求解。若更新预算随输入变化，给出部分顶点覆盖的精确归约。每拍原本都有合格码。物理电路能否生成这类最坏序列仍待证明。
- **固定目标 Y。** 在给出的 +30% 电感失配整机输入上，要求容忍 ±2 个码单位时，原八码允许的独立时间偏移最多 169 拍，且至少要更新两次。离线区间计算表明，加入 12758 或 12759 中任意一个就能以一次更新承受 ±1362 拍。后者对应 13.62 ms 的写入切点偏移，未测试处理器延迟或硬件误差。
- **已完成的整机对照。** 2619 拍换为 12770 和 3981 拍换为 12820 均复现 Y，3982 拍换为 12820 则复现恒码 A。三组前码都是 12761。没有把新增码仿真写成实测结果。恒码 A 已满足原开通和压差要求，复现 Y 所需的更新不等于达标必需的更新。
- **原始寻优问题。** 随附九组权重指标和降阶模型的性能边界。先验证候选轨迹质量和开通代价，再决定是否值得复现。[数据字典](evidence.md)

## 复算

在仓库根目录用 Python 3.10+ 与 NumPy 运行，保留断言。

~~~bash
python -B note10/verify.py
~~~

程序只读随附数据。它检查图构造、短序列全部偏移、幅值阶梯、单次切点、临界值两侧、降阶重数及评价值。最后输出 PASS。数据包括 [九组权重](weights.csv)、[降阶类别统计](reduced.csv)、[两条轨迹整数资格](intervals.csv)、[整机对照](runs.csv) 与 [变化的开通窗口](windows.csv)。区间及汇总均为仿真派生数据。公开包未附原始波形、完整模型与整棵降阶树，不能从这些文件独立重建模拟器或重新核对全部逐字段相等性。

## English summary

A schedule uses an existing codebook and may introduce new integer codes, each charged once. At each time, a closed integer interval specifies which codes can reproduce a prescribed command. We bound the number of nominal changes and require feasibility under all allowed time shifts and amplitude errors. For an abstract family with one interval per step and an available original code at every step, adding codes for vertices C makes the optimal number of changes exactly four times the edge count minus the number of edges covered by C. This yields a restricted decision hardness result for review.

For one simulated NPC command sequence, an extra nominal code restores a one-change schedule under a two-unit amplitude error and independent timing shifts of up to 1362 samples. This is an offline result. The logged full-model runs use the original dictionary without injected errors. The construction does not establish hardness for a specific physical converter, universal priority or a safety guarantee.
