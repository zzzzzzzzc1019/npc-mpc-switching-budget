# 研究札记 16　已有理论与本次增量

**结论。** 可以公开为一个有明确计算条件、可被反例推翻的技术记录。公开检索没有据以判定全球首创的充分证据。本记录不宣称首次提出分段仿射权重区域、首次以短时域进行优化、首次对变换器电流质量给出下界或首次预测参数变化引起的动作变化。

### 本项目以前已经给出的内容

- [M2 1.0.0](https://doi.org/10.5281/zenodo.25684651) 研究冻结轨迹上的开通预算反求及给定权重网格上的最优性。
- [前一版 D2 迁移记录](https://github.com/zzzzzzzzc1019/npc-mpc-switching-budget/blob/7fa4c897ba2b243af6ad54ce456fbdf7e65ea27d/M2-extension/D2/transfer.md) 已检查首次失败前缀和动作差异。本次改动中点权重，并选择开通次数相同、开关惩罚相消的竞争动作。公开保留原控制器的配对摘要。
- [第 15 篇札记](https://github.com/zzzzzzzzc1019/npc-mpc-switching-budget/blob/7fa4c897ba2b243af6ad54ce456fbdf7e65ea27d/note15/README.md) 已研究首拍半平面、无穷远排除和离散写入。该研究的历史窗口、初态与新决策数不同。本篇 52% 仅比较**本篇冷启动模型**下的两个矩形。

### 易混淆的相邻理论

1. Habibi、Khaki Sedigh，2008，[Suboptimal Control of Hybrid Systems Using Approximate Multi-Parametric MILP](https://skoge.folk.ntnu.no/prost/proceedings/cdc-2008/data/papers/0192.pdf#page=2)，第 II 节提到多参数混合整数优化中分区域仿射结构及不连续性。本篇展示的是两个电感工况的开闭端冲突，附实际动作、差压失效时刻及数字首码。
2. Beccuti、Geyer、Morari，2004，[Temporal Lagrangian Decomposition of Model Predictive Control for Hybrid Systems](https://tobiasgeyer.org/BeGM04_LagrRel.pdf#page=2)，第 1–2 页给出时间分解和松弛下界。本篇放开块间连接，在块内用一拍锁存下的预测误差关系、共同差压和全部赢家比较检验固定权重矩形。一般分解原理和下界累加均为已有数学工具。
3. Jin、Kulić、Mou、Hirche，2018，[Inverse Optimal Control from Incomplete Trajectory Observations](https://arxiv.org/abs/1803.07696)，利用已观察轨迹片段识别代价权重。本篇的块首状态及动作未知，任务是排除整块权重的竞争力，不要求获得其实际轨迹。
4. Miller、Karamanakos，2025，[多电平变换器最优脉冲模式](https://arxiv.org/abs/2512.07585)，以及 Miller、Karamanakos、Geyer，2025，[单相变换器电流谐波畸变下界](https://arxiv.org/abs/2512.08201)，通过混杂最优控制、矩松弛或半定规划给出调制失真下界。本篇固定预测控制判决结构，对双权重域内的跟踪误差平方和给出下界。目标与自变量均不同，不能直接比较数值高低。

**查阅范围。** 在公开作者稿、正式出版元数据、预印本和中文资料中比对 NPC weighting factor selection、inverse method for hybrid automata、piecewise linear algebra、time decomposition lower bounds、optimal pulse patterns、FCS-MPC branch and bound、三电平中点电压权重整定等方向。未完成全部付费全文、专利族和学位论文的系统排查。以下将可从已有工作直接推出的内容与本篇的特定数值证据分开。


## 1　最接近的工作

表内“原文”表示核对了指定命题或段落。“摘要”只支持列出的正面事实，不用来证明论文没有给出某个结果。

|研究环节|来源和查阅层次|已覆盖内容|与本札记的关系|
|---|---|---|---|
|局部下边界的一般形态|E. D. Sontag，1982，[Remarks on Piecewise-Linear Algebra](https://sontaglab.org/FTPDIR/sontag_remarks_picewise_linear_algebra_pacific_j_math_1982.pdf#page=5)，原文引理 2.4、2.5|含等式、严格不等式、布尔组合及量词的线性关系定义 PL 集。图为 PL 集的映射能在有限多面体划分上逐片仿射。|下文给出直接推论。本研究关注特定 NPC 物理条件下无需展开全部前缀即可锁定一段边界、确定其斜率并证明紧性。|
|固定行为反求参数|L. Fribourg、U. Kühne，2013，[Parametric Verification and Test Coverage for Hybrid Automata Using the Inverse Method](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/FK-ijfcs13.pdf#page=9)，原文算法 1、命题 8|在线性混杂自动机假设下，逆方法终止时输出保持离散轨迹集合的参数区域。抽象掉延时。|M2 须证明相同命令保持同一数值状态、评价时刻与物理指标，且需区分覆盖一个等价子域与刻画全部参数。|
|给定行为的目标反演|A. Y. Ng、S. Russell，2000，[Algorithms for Inverse Reinforcement Learning](https://people.eecs.berkeley.edu/~russell/papers/ml00-irl.pdf#page=3)，原文定理 3|有限折扣 MDP 中，用线性不等式刻画使指定策略最优的奖励。|M2 为有限时域逐拍同分裁决和具体闭环前缀，需另证可实现性与最坏工况排除。|
|显式控制与区域划分|A. Bemporad、M. Morari、V. Dua、E. N. Pistikopoulos，2002，[The explicit linear quadratic regulator for constrained systems](https://doi.org/10.1016/S0005-1098(01)00174-1)，出版方摘要与引言|多参数二次规划给出以初始状态为自变量的连续分片仿射反馈。|M2 以权重为自变量，有离散动作和跳变，不能套用其连续性。|
|FCS-MPC 未来代价剪枝|L. M. Hartmann、O. Karaca、T. Dorfling、T. Geyer，[2023 预印本、2024 修订](https://arxiv.org/abs/2312.05916)，[原文命题 1 及证明](https://tobiasgeyer.org/HKDG25_swfLimFCSMPC.pdf#page=5)|借助滤波系统的非负性，取未来无切换来下界未来开关频率松弛代价，剪除球形译码的动作分支。|不能把无切换电流误差直接当作所有动作的下界。要排除双权重区域需证明该域全部延续的硬失败或实际计分误差下界。|
|混杂系统分支定界|B. Legat、R. M. Jungers、J. Bouchat，2021，[Abstraction-based branch and bound approach to Q-learning for hybrid optimal control](https://proceedings.mlr.press/v144/legat21a.html)，PMLR 摘要|交替模拟、近似动态规划与拉格朗日对偶相结合，逐步细化用于定界的 Q 函数。|独立贡献需落在可比的 NPC 硬限制与可证计算收益。|
|NPC 解析调权|T. Geyer，2017，[Algebraic Weighting Factor Selection for Predictive Torque and Flux Control](https://www.tobiasgeyer.org/Geye17_WeightingFactors.pdf#page=1)，原文摘要及建模段|代数求取转矩与磁链权重，三电平 NPC 例中固定中点电位。|M2 要同时处理实际中点偏差、滚动预算、闭环时序和多工况要求。|
|有限决策与权重步长|S. A. Davari 等，2023，[Discrete Optimization of Weighting Factor in Model Predictive Control of Induction Motor](https://doi.org/10.1109/OJIES.2023.3333873)，IEEE 摘要及[正文第 4–5 页索引片段](https://ieeexplore.ieee.org/ielx7/8782706/8955964/10330016.pdf#page=4)|利用动作数有限和单权重判决精度分析选择离散权重，讨论最敏感区间，并用感应电机试验台比较。|按决策敏感区生成步长已有先例。双权重跨拍、严格端点、多工况和完整目标的无漏解证明须另做。|
|NPC 双权重与滑窗指标|X. Zhang 等，2026，[IEEE TPEL 41(6), 9667–9679](https://doi.org/10.1109/TPEL.2025.3644891)，[IEEE 摘要](https://ieeexplore.ieee.org/abstract/document/11301625/)|将开关与中点权重作为输入，滑窗开关频率和中点电压峰值为输出，用紧格式动态线性化模型进行数据驱动调整。|双权重和滑窗目标已有先例。M2 的区别应由无需历史实测、覆盖指定权重区域、可核查的最优性证据来体现。|
|中文 NPC 多目标调节|田亚卓、张勇军、肖雄、刘辰伟、郭强，2024，[一种三电平NPC整流−逆变调速系统的无权重系数模型预测控制策略](https://cje.ustb.edu.cn/article/doi/10.13374/j.issn2095-9389.2024.03.01.003?viewType=HTML)，期刊中英文摘要|序列并行结构协调多个目标，涉及中点电压与开关频率。|可作为结构对照。须在相同约束、相同延迟及计算预算下比较。|

## 2　为何一般的有限分片结论不能单独主张首创

约定 $v,w\ge0$ 为固定权重。有限时域、有限工况、有限动作、初态已给定，固定命令前缀后状态和物理指标与权重无关，逐拍比较对 $(v,w)$ 仿射，同分优先级固定。用 $F(v,w)$ 表示通过指定验收的谓词。每条通过的前缀给出有限个开闭半平面的合取，所有通过前缀的析取再对工况取合取。其长度可能很大，但仍是有限线性公式。

对非空切片定义 $L(w)=\inf\{v:F(v,w)\}$。其图为

$$
(\exists v\,F(v,w))\ \land\
\forall v\,\big[F(v,w)\Rightarrow v\ge r\big]\ \land\
\forall\delta>0\,\exists v\,\big[F(v,w)\land v<r+\delta\big].
$$

Sontag 引理 2.5 给出图为 PL 集，引理 2.4 给出 $r=L(w)$ 在有限划分上逐片仿射。点是否可取由 $F(r,w)$ 决定。允许孤立切片与跳变。此结论不保证边界连续、切片向上封闭、分片数量小、整数格点可达、无限工况覆盖或整机浮点同判。
