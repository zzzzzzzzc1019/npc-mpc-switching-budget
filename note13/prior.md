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

## 对补充结果的反向查新

对照 [Zhang 等的论文与全文入口](https://www.researchgate.net/publication/398800100_Data-Driven_Quantitative_Multi-Objective_Finite-Control-Set_Model_Predictive_Control_for_Three-Phase_Three-Level_NPC_Inverters) 可知，在 NPC 上用两个权重共同调节开关频率和中点电位，已有直接实验研究。这里的区别在于保留原加权控制器，给出何种参数能通过指定逐窗验收、何时有限场景排名会改变的证据。不能笼统地把通过滑窗数据反求权重写为首次。

|可核对的邻近工作|须放弃的笼统主张|本项目可以具体核查的区别|
|---|---|---|
|[Parreaux、Piribauer、Baier，2023，反事实因果与轨迹距离](https://arxiv.org/abs/2310.01001)|用轨迹距离找最少改动本身是新的。|在允许的多值码集合内检验每一条序列，包含离基线远的序列。|
|[Fionda、Ielo、Ricca，2026，有限轨迹时序逻辑解释预印本](https://arxiv.org/abs/2610.35169)|单个时刻可以决定一类轨迹的合格性，这个抽象思想是新的。|从实际候选评分和一拍锁存方程，分别覆盖成功与失败的全部补全。|
|[Maragno 等，2024，鲁棒反事实区域](https://doi.org/10.1287/ijoc.2023.0153)|对邻域所有点证明结果改变本身是新的。|第 844 拍的局部证明直接描述完整合格集合。它还指出从基线改 6 码最少，但该拍向下错 1 码就会失效。|

新补充的可证伪主张集中在两个位置。一是把评分交换根两侧的轨迹重新拼接，给出七个具体失效分支各自的最大区间。二是用两个严格名次和一个具有正宽度的电感域，证明两组设计都合格时的唯一最优换位。两者均限于给定有限时域和公开种子。前者不能声称找到全部坏点，后者不能声称完成连续全域最优设计。离散窗取最大值、区间覆盖、集合腐蚀、场景扩充和排序不等式本身均为通用工具。

## 连续域与离散试验的界线

补查关键词包括 finite reducibility、scenario reduction、worst case not attained、discrete-time polynomial parameter synthesis、hybrid systems guard、NPC FCS-MPC tie breaking、inductance mismatch 和 grid sampling。公开摘要没有提到某项结论，不能作为该工作从未涉及它的证据。

|核查对象|已有内容|本札记的限定|
|---|---|---|
|[Khan 等，2022，IEEE Access](https://doi.org/10.1109/ACCESS.2022.3213282)|间接预测控制的权重与 LCL 闭环极点关系，考虑电网电感变化。|本例用离散动作选择下的逐拍分差和同分顺序。|
|[Dinh 等，2022，定理 3.1](https://doi.org/10.1080/02331934.2022.2031192)|凸无限规划的可约性与强对偶。|有限设计集只需逐行命中见证，无须借用凸性。|
|[Fairbrother、Goerigk、Khosravi，2024 预印本](https://arxiv.org/abs/2410.08863)|已区分保最优值及最优解、保各决策的最坏值。|讨论连续电感下的真实可取点、网格可取点与非实际的单侧极限。|
|[Hanasusanto、Kuhn、Wiesemann，2015，例 1](https://optimization-online.org/wp-content/uploads/2014/03/4294.pdf)|离散补救决策下紧不确定集上的最坏值可以不取到。|用原 NPC 名义两步评分和真实锁存更新构造一个不同的明确实例。|
|[Vidal 等，2001，定理 1](https://doi.org/10.1109/CDC.2001.981057)、[Dreossi，2016，Sapo](https://arxiv.org/abs/1607.02200)|半代数混杂系统推理、离散多项式系统可达性与参数综合。|固定电感倒数，利用 NPC 相邻换级、开通史、同分归属与滑窗约束限制候选根数。|

**具体可复查的差异。** [短时域构造](sampling.md)的三项评分在网格测不到的点相等，编号优先级选中两侧都不选的动作，令实际压差越界。参考量微扰把单点变为宽度可夹界的整段。同一评价方式下还有选对权重却无法通过任何有限真实工况集复现最优值的例子。前两项必须区分“固定实例各层都错”与“每个预定深度都有一个会错的实例”。没有把普遍的网格漏检、集合覆盖、可约性概念、上确界不取到或分段多项式求根作为单独首创。

在已核对的文献中，未见直接给出这组 NPC 评分、真实压差、二分网格及两种不同失败方式的同构构造。能确认的是本仓库给出的构造、证明与可复查代码。无法据此确认全领域发表优先权。
