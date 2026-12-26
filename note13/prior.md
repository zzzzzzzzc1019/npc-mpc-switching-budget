# 查新范围与可以主张的贡献

[札记 13](README.md) · [札记 12 的比较](../note12/comparison.md)

公开文献、预印本和作者稿的定向对照，未做完整的专利检索或独立同行评审。检索采用 NPC FCS-MPC、switching weight、neutral-point voltage、inductance mismatch、statistical model checking、worst-case constraint violation、parameter synthesis、trace preservation、Taylor models、system repair、implementation uncertainty 等组合，并检索中文三电平 NPC 整流、权重和开关频率。能获取全文的条目核对相应方法，只能核对摘要的条目不推断全文没有某个定理。

## 电力电子方向

|先例|已经覆盖的内容|本项目具体比较量|
|---|---|---|
|[Geyer，2018，设计权重的解析关系](https://www.tobiasgeyer.org/Geye18_Weights.pdf)|对不同控制目标间的权重建立解析关系。|这里把权重写入码映射到每拍所有合法候选的评分差，检验一条闭环轨迹能维持多大的参数范围。|
|[Rojas 等，2017，TIE，式 21–23](https://www.tobiasgeyer.org/RAKGG17_PV.pdf)|在 H-NPC 控制里用滑动窗口估计开关频率并对超限加惩罚。|三相总开通次数在控制器外逐窗验收。第 1995 拍的不可逆违规来自首窗内已经积累的非负整数。|
|[Novak、Nyman、Dragičević、Blaabjerg，2018，EPE](https://vbn.aau.dk/ws/files/289310500/EPE2018.pdf)|三电平 NPC 参数不确定性、代价权重与统计模型检验已有直接工作。|选定的电感连续区间上逐个证明评分差，并对允许的每拍整数码序列作全称判定。|
|[Bonaldo 等，2025，Energies](https://www.mdpi.com/1996-1073/18/12/3132)|并网三电平 NPC 的常规与序贯预测控制、延迟和电感变化已有硬件在环比较。|本项目只报告给定模型上的定量失效见证，未做到该文的硬件在环验证。|
|[Zhang 等，TPEL，2025 在线，2026 卷期，IEEE 摘要](https://ieeexplore.ieee.org/abstract/document/11301625/)|以开关和中点权重为输入，用紧格式动态线性化调节滑窗开关频率与中点偏差。|这里先给出固定权重的有限集合排名，再限定权重可变化的幅度，求必须命中的决策拍。|
|[田亚卓等，三电平 NPC 无权重控制](https://doi.org/10.13374/j.issn2095-9389.2024.03.01.003)|代价函数去权重已有工程路线。|本项目固定原加权结构，只改动开关权重。|

## 数学与系统验证方向

- [Zagorowska、Falugi、O'Dwyer、Kerrigan，2024](https://arxiv.org/abs/2303.08540) 研究迭代加入违规场景，并指出内部最坏值可能被端点法漏掉。因此，发现网格失效这一抽象现象已有先例。
- [Bertsimas、Nohadani、Teo，2010](https://doi.org/10.1287/ijoc.1090.0319) 与 [Hughes、Goerigk、Wright，2019](https://arxiv.org/abs/1809.02437) 已处理实现误差下的鲁棒设计。整段固定写入误差与每拍可独立改写有不同量词。
- [André 等，2008](https://www.sciencedirect.com/science/article/pii/S1571066108004921) 和 [Fribourg、Kühne，2013](https://doi.org/10.1142/S0129054113400091) 提供离散行为保持的参数反求先例。[Chen、Ábrahám、Sankaranarayanan，2013，Flow*](https://home.cs.colorado.edu/~srirams/papers/cav2013-flowstar.pdf) 使用 Taylor 模型包络可达集。此处给出 NPC 矩阵的统一范数界，固定电感的二次余项、严格评分端点和动作用码的极值规则。
- [Ergurtuna、Yalcinkaya、Aydin Gol，2022](https://doi.org/10.1007/s00236-021-00403-z) 讨论基于时序逻辑的自动修复。本文的局部问题要求在约束状态反馈内部，以可写码的最大偏离为代价，对所有受限策略给出必要条件。
- 给定全部损失后的定长滑窗最大值取最小，已有[公开算法问题](https://www.hackerrank.com/challenges/queries-with-fixed-length/problem)。滑动集合的收缩与[数学形态学中的腐蚀](https://www.cmm.minesparis.psl.eu/~serra/cours/pdf/en/ch2en.pdf)有关。本文不主张这些基础运算的新颖性。

## 保留的具体主张

在已查材料中，尚未识别同一个三相 NPC 闭环算例同时给出下列可复核结果的直接等价先例。

1. 唯一有限网格最优解、分离全部竞争码的下界，以及两种不同物理约束的内部连续失效见证。
2. 同一电路的命令保持区间，具体的首个对手、平局端点归属以及独立的有理点复算。
3. 从失效轨迹推出必需改写幅度、必须命中的采样拍，并以一拍干预及其左右时间对照验证。

这是本仓库的可复现案例和证明方法。数字本身特定于给定快照。一般性、跨初态有效性、硬件适用性和文献优先权分别需要更多证据。公开提交只为版本和时间留档。
