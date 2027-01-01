# 三电平 NPC 预测控制能否提前保证下一周期的开关预算？

**Can a three-level NPC rectifier certify its next-window switching budget?**

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · 开放问题、数学推导与反例

**[数学工作总索引 · 从九组权重寻优到闭环预算与最小字典增补](MATH.md)**

**最新研究札记 20 · [容差改变闭环命令后，三电平 NPC 还能达到怎样的跟踪性能？](note20/README.md)** · [物理下界](note20/physical.md) · [闭环容差界与反例](note20/tolerance.md) · [最少干预](note20/TAC_B1_K2/README.md) · [整机对照](note20/paired/README.md)

在给定低电感范围内排除 1.44 A 跟踪目标。在另一标称构造实例上，2000 拍内的容差尾部固定时允许向上 40 码，逐拍独立变化时只保证 14 码。附计算程序、局部周期轨道证明、六组已有整机仿真及 455 行冻结重评分。

**研究札记 19 · [共同权重下的性能保持与命令保持](note19/README.md)** · [多工况倍率与取等条件](note19/proof.md) · [单管边界与量化误差](note19/NPC.md) · [复算包](note19/FCS_performance_reproducibility.zip)

在两类标量二元系统中给出半径比的精确上界及差额分解。另在三电平 NPC 降阶模型中复核两条单管开通从 151 增至 152 的路径，检验量化步长的储存误差。D2 整机试验脚本已提供，结果待验证。

**研究札记 18 · [逐器件限频下的 NPC 双权重选择](note18/README.md)** · [Lean 4 证明与数据包](note18/LeanPaper2.zip) · [主定理](note18/LeanPaper2/Npc/Controller.lean) · [证明范围](note18/LeanPaper2/README.md)

Lean 内核检查了给定命令档案中的超限证据和六条保留历史的逐窗峰值。全域最优性已写成条件定理，原搜索树是否覆盖所有可能胜出的参数仍待验证。

**研究札记 17 · [性能要求改变多少，三电平 NPC 预测控制才需要重选权重？](note17/README.md)** · [七页报告](note17/kit/M2-design-limits.pdf) · [数学推导](note17/kit/公式与证明.md) · [复算包](note17/M2-design-kit.zip)

在指定降阶权重切片和 6001 个电感点上，计算一对权重保持唯一最优的预算与压差范围。另在 51 对整机仿真候选中检验减少一次开通的影响。两个模型的共有候选各通过 15 对，只有 13 对一致。

**研究札记 16 · [局部精确权重下边界与高权重提前排除](note16/README.md)** · [English PDF](note16/Note16.pdf) · [中文证明](note16/repro/m2_joint_r3/proof.md) · [复算](note16/repro/m2_joint_r3/复算说明.md)

**研究札记 15 · [从电路约束确定权重范围、写入步长和最小修正](note15/README.md)**

在指定三电平 NPC 降阶模型中，从物理约束生成双权重外包，计算固定开关码时中点权重的全部最优区间。在一个实数矩形内给出完整最坏损失分区，并核验新增电感工况后恢复开通预算与压差约束所需的最小改码量。[二维判决图](note15/strip/README.md) · [新增工况与最小修正](note15/check7/README.md) · [复算入口](note15/test.py)

**[M2 补充研究 · 最优权重能经受哪些新增工况？](M2-extension/README.md)** · [18 档预算最优权重](M2-extension/budget.md) · [保优半径证明](M2-extension/proof.md) · [整机等查询比较](M2-extension/D2/README.md) · [首次失败复用与调权反转](M2-extension/D2/transfer.md)

保留原网格并追加工况时，首次改变开关命令、失去唯一最优和违反硬预算发生在不同边界。补充研究给出两个降阶算例的连续邻域与端点，并用新的 D2 对照检验解析反求和剪枝。

**独立报告 M2 · [三电平 NPC 预测控制的解析权重反求与有限网格最优性认证](M2/README.md)** · [PDF](M2/M2-report-v1.0.pdf) · [复核记录](M2/AUDIT.md) · [Zenodo](https://doi.org/10.5281/zenodo.25684651)

在指定快照和 601 点降阶试验中，(0.90, 0.007054) 在 95,025 对固定权重中唯一最优。补入电感比例 1.2978 后，它违反开通预算。报告给出可重放证据、直接反求不及二分的对照、整机差异和第 12 篇零损失边界的修正。

**研究札记 14 · [调权与给容差，何时能达到相同的 NPC 控制目标？](note14/README.md)**

[33 组整机复核](note14/confirm.md) · [两类方法各 22525 组公平选参](note14/closed.md) · [实数价格排除与双向复现](note14/continuous.md) · [容差最小整码修复与 11451 点检验](note14/refine.md)

[两倍与三倍界的 NPC 取等构造](note14/sharp.md) · [几何判据](note14/dual.md) · [整窗参数反求](note14/loss.md) · [四目标与三项阈值](note14/four.md) · [S23 整机干预](note14/deadline.md)

**研究札记 13 · [601 点的唯一最优权重，为什么在两点之间失效？](note13/README.md)**

**[整机 52 次仿真与三条历史对照](note13/transfer.md)** · [八个容易漏掉的滑窗](note13/s23.md) · [两个工况要求方向相反的调节](note13/joint.md) · [降阶排名换位](note13/ranking.md) · [七段失效区间](note13/regions.md)

在五对参数和七个共同工况中，压差上限 8 V、逐窗预算 1777 时只有 P05 合格。预算改为 1778 时，P03 的最坏电流跟踪误差更小。两者的选择差异可追溯到具体的窗口。

[无限二分仍会选错的 NPC 构造](note13/sampling.md)和[有限工况保留连续最优值的条件](note13/support.md)回答两个不同的问题。一组权重可以在每轮采样中胜出，仍在漏掉的电感上失效。反过来，有限试验也可能选对权重，却永远低估真实的最坏误差。

给出[固定电感下的前缀证明](note13/proof.md)和[决定双合格性的单个时刻](note13/decision.md)。在指定的窄电感区间和整数码范围内，用十个分支核对全部逐拍改写序列。数学结论限于公开的降阶快照。

**研究札记 12 · [开关权重选得好，怎样用尽量少的计算复核？](note12/README.md)**

对照固定写入误差和有限电感场景，给出[最少记录与最少共享评分工作之间的锐界](note12/proof.md)，并分列[整机仿真及失效条件](note12/experiment.md)与[已有工作](note12/comparison.md)。

**研究札记 11 · [开关权重反求正确，为什么写回仍会超预算？](note11/README.md)**

从 [三道门限与窗口秩](note11/proof.md) 计算最小开关权重，核对 [D2 整机记录](note11/records.md)。对给定降阶模型，证明反复从同一快照写回最小码可以产生 [对格距区间成立的二、三周期](note11/cycles.md)。附两种复算程序和[已有研究对照](note11/comparison.md)。

**研究札记 10 · [给定更新预算，控制器还缺几个容差码？](note10/README.md)**

一般单区间模型下给出部分顶点覆盖的[精确归约](note10/proof.md)。另列[九组原始指标、降阶性能表与整机代表点](note10/evidence.md)，区分优化物理性能与复现指定命令。附[文献对照](note10/comparison.md)和[复核程序](note10/verify.py)。新增码的鲁棒性是离线结论。

**研究札记 9 · [两个容差值能承受多少写入偏移？](note9/README.md)**

在同一数轴上的区间请求中，允许重新选取两个名义值。给出时间误差、幅值误差和更新次数的联合判据。附[证明与 3970 拍实例](note9/proof.md)、[前作分界](note9/comparison.md)和[复核程序](note9/verify.py)。结论针对指定命令的离线复现。

**研究札记 8 · [参数写入有时间偏差时，目标命令最多需要多改几次参数？](note8/README.md)**

用原切点两侧的额外可用码数，给出有解条件下的更新次数上界。附[两种时移的极值证明和字典反例](note8/proof.md)、[已有理论对照](note8/comparison.md)和[复算程序](note8/verify.py)。三份离散输入中一份取等，两份未取等。

**研究札记 7 · [复现指定开关路径，要多付出几次参数更新？](note7/README.md)**

在同一降阶快照的一个连续电感小区间，满足压差和开通预算只需三次容差更新，单表复现指定动作路径至少需要四次。限制为三次更新时，容差小数位与电感估计误差共同改变最少选表数。附[证明条件](note7/proof.md)、[复算程序](note7/verify7.py)和[文献与审计](note7/audit.md)。结论限于指定实例。

**研究札记 6 · [3,970 次容差选择中，哪一次决定双约束是否成立？](note6/README.md)**

从指定仿真快照出发，允许在窄区间逐拍选择容差。标称模型中只有第 3288 号决策影响整段是否达标，另一个动作分歧不影响结论。实际电感比处于 1.0001 附近的一个小区间时，所有这些调参序列都会提前越界。附[证明条件](note6/proof.md)与[可独立运行的区间程序](note6/verify.py)。结果限于指定的降阶续算和参数域。

**研究札记 5 · [临界事件与数字容差的局部认证](note5/README.md)**

同一电感带中的两个临界点从 20 拍持续至 46 拍，随后消失。第 49 拍，两个当拍开通数相同的动作产生了另一处临界点。附[短窗证据](note5/physical.md)、[抽象反例](note5/abstract.md)和[2,000 拍局部证书](note5/control.md)。完整电感域的事前预算保证仍然开放。

前序记录 · [抽象分支极值](05-budget-geometry.md) · [物理前缀与连续电感](09-robust-windows.md) · [异步前缀](11-async.md) · [11 拍物理证书](12-physical.md)

## 初始问题

> 在一个 20 ms 窗口开始之前，仅根据此刻已经掌握的信息，能否证明既定的有限控制集预测控制器在接下来的 2,000 拍中，合计开通不超过 1,777 次？

这个问题来自 10 kV、1 MW 固态变压器前级三相三电平 NPC 整流器的降阶仿真。每拍最多有 3 次开通。控制器先保留电流与中点电位性能足够好的动作，再从中选开通次数最少的动作。允许牺牲多少性能，由容差 $\varepsilon$ 决定。

在一段**已经发生的轨迹**上，可以精确求出满足预算的最小容差。下一周期的电流、可用动作和代价会随闭环演化。历史统计量能否继续保证预算，是另一个需要证明的命题。

## 一个可复查的反例

在策略 B 下复制同一段 22,000 拍的历史。第 12 窗开始时，参考幅值均为 0.5 pu，容差均为 0.001232967195180181。用这个容差回放上一窗，恰好得到 1,777 次开通。从新窗的第二个采样点起，仅改变未来参考幅值。

| 下一窗的参考幅值 | 决策开通 | 同窗门极开通 | 决策超出预算 | 窗内重置 |
|---|---:|---:|---:|---|
| 保持 0.5 pu | 1,790 | 1,791 | 13 | 否 |
| 降至 0.4 pu | 1,694 | 1,695 | 0 | 否 |
| 升至 0.6 pu | 1,866 | 1,867 | 89 | 否 |
| 1 ms 斜坡升至 1 pu | 2,518 | 2,519 | 741 | 否 |

同一历史对应守约和越界两种结果。只要允许的未来包含表中越界分支，就不能给这个控制器在该初态下出具无条件保证。这个反例没有排除其他控制律或带有额外先验信息的情形。

## 数学问题

在每拍建立三个“把开通数限制到 0、1、2 次分别需要多少容差”的阈值。把一窗的 6,000 个阈值升序排列，采用从 1 开始的下标。若整个下一窗使用同一容差 $x$，令 $q$ 为该窗第 4,223 个有序阈值。需要核验

$$
\sup_{\omega\in\Omega(\mathcal I^-)} q_{w+1}^{\pi,x,\omega} \le x .
$$

$\pi$ 是既定控制器，$\mathcal I^-$ 是窗前信息，$\Omega$ 是与这些信息相容的非空未来集合。每个未来都要按同一控制器重新演化。**开放问题是如何在窗前得到这个最坏值的可信上界，并说明计算开销、适用域和重复运行的条件。** 若窗中重置容差，必须改用逐拍计数。

## 阅读与复现

1. [推导 I · 从权重决策边界到冻结预算反求](01-model.md) 介绍延迟、中点电流、非支撑决策和次序统计量。
2. [推导 II · 从历史恒等式到事前保证](02-guarantees.md) 给出量词、证明、条件界、窗内重置和递归可行性要求。
3. [复现实验与数据字典](03-experiments.md) 解释同历史分叉、固定权重对照和证据边界。
4. [相关工作与问题分界](04-references.md) 列出可以核查的先例及其与本问题的关系。

已有 Python 3.12 和 NumPy 的环境中，在仓库根目录运行以下命令。第一条命令新建输出目录，第二条将计算结果和随附快照对照。

~~~bash
python simulate.py run01
python verify.py run01
~~~

只核对随附结果时，运行 `python verify.py`。可直接查看 [93 条分支](forks.csv)、[9 个冻结窗口](separation.csv) 和 [前缀条件示例](prefix.csv)。

## English summary

For each sample, three thresholds encode the minimum performance tolerance needed to allow at most zero, one or two turn-ons. With a fixed state trace and an unchanged fallback, the total count equals the number of thresholds strictly above the tolerance. For 2,000 samples and a budget of 1,777, the minimum feasible tolerance is the 4,223rd smallest threshold, when finite.

We ask when the next window can be certified **before it starts**. A paired simulation uses exactly the same controller history and the same tolerance. Opposite 0.1 pu changes produce 1,694 and 1,866 turn-ons, respectively. Neither branch resets the tolerance. This falsifies unconditional transfer for this policy and admissible set. The note separates a counting identity, conditional sufficient bounds and a numerical counterexample. A robust certificate covering the full operating domain remains open here.

## 版本与引用

这是一份可修订的公开研究记录。引用时请注明作者、标题、版本和所用 Git 提交的永久链接。欢迎提供更直接的先例或可复现的反例。

本文不主张首次提出 ε 约束、次序统计量、切换次数约束或有限时间平均约束。这里的开通次数是理想模型中的事件数，无法单独证明器件损耗、热安全或实机可用性。
