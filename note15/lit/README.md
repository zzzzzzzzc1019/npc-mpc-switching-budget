# M2 双权重搜索的查新复核

检索对象是 [本篇的证书计数问题](../confirm/README.md) 中的闭环命令保持、三条轨迹覆盖、未决点选择和最小证明规模。检索范围包括公开论文全文、作者存档和公开摘要。未进行付费库穷尽检索、专利检索、正式查新签字或 MATLAB 实验。下述“已核验”限定为核过相应原文段落。项目实例数值沿用第二轮记录，其再现性须由计算复核单独评定。

**审计结论**　命令保持域、从保持行为放宽到保持坏性质、合并反例覆盖、跳过已覆盖格点，都有明确的数学或算法先例。已有研究甚至给出了把坏状态投影取并、提前停机保留有效坏域、继续选择未覆盖整数点的完整过程。建议把成果写成有限工况三电平 NPC 的可独立核验实例与实现，具体贡献放在物理约束、实际裁决、数值误差、少量轨迹的覆盖及必要性上。公开资料未建立全球首创性。

## 1　最接近的原文及重合程度

### 1.1　最强直接先例涉及整套排除过程

**[已核验全文相关章节]** Étienne André、Giuseppe Lipari、Hoang Gia Nguyen、Youcheng Sun，2015，[Reachability Preservation Based Parameter Synthesis for Timed Automata](https://doi.org/10.1007/978-3-319-17524-9_5)，NFM。见[作者全文](https://www.loria.science/andre/documents/reachability-preservation-based-parameter-synthesis-for-timed-automata.pdf#page=9)第 3 节。

* 算法 1 的第 9 行把到达坏位置的状态约束投影到参数空间，并将其并入已知坏域。命题 2 与定理 2 在算法终止的条件下保证返回范围保持参考点的可达性真假，不要求返回所有同性质参数。
* 定理 3 允许在已经发现坏状态时提前结束，已积累的坏域仍有效。尚未见坏状态时提前终止不能证明安全。
* 第 3.3 节明确指出只保持可达性可让同一区域包含不同轨迹集。正文选第一个未覆盖整数点，算法 2 允许任选未覆盖整数点。给定有界整数格，已查格点可由约束片批量覆盖。此结论不保证格点之间的全部实数点都已覆盖。

这构成对“从全场景轨迹一致改成只保持不可改善性质，再按覆盖边界选择下一点”这一抽象主张的实质先例。原文研究参数化定时自动机。其假设不直接验证 NPC 的电流和电容递推、标幺化方式、浮点执行或整机时序。把原方法用于这里须另行给出下文的归约和误差证明。

**[已核验全文相关章节]** Laurent Fribourg、Ulrich Kühne，2013，[Parametric Verification and Test Coverage for Hybrid Automata Using the Inverse Method](https://doi.org/10.1142/S0129054113400091)，IJFCS 24。见[作者机构全文](https://lsv.ens-paris-saclay.fr/Publis/PAPERS/PDF/FK-ijfcs13.pdf#page=10)命题 8、第 4.2 节及例 10。在线性混杂自动机和算法终止的假设下，参考点所在的一个凸区域保持相同离散轨迹集。作者明说该区域一般并非最大，规定步长的测试点已覆盖时仍可能留有连续空隙。第 4.2 节已经讨论轨迹相同可能过强。该文不能直接推出相同命令必有相同 RMS 误差，后者还需要固定工况、初态、外部输入，且权重只通过命令影响状态。

**[已核验全文相关章节]** Goran Frehse、Sumit Kumar Jha、Bruce H. Krogh，2008，[A Counterexample-Guided Approach to Parameter Synthesis for Linear Hybrid Automata](https://doi.org/10.1007/978-3-540-78929-1_14)，HSCC。见[作者全文](https://users.ece.cmu.edu/~krogh/papers/FJK08.pdf#page=11)第 5 节算法 1、命题 5、6。其精确操作将反例路径约束投影到参数空间再作集合差。仅证明保留的点安全，可能丢掉其他安全点。要主张排除时保留所有可能的最优解，必须确保剪掉的点都确证失败，或已严格劣于有效上界。原文对参数单调的加速条件不能直接用来假设闭环权重单调。

### 1.2　轨迹多面体、工况下界和最小证明规模

**[已核验题录与公开摘要]** Orna Kupferman、Moshe Y. Vardi，2001，[Model Checking of Safety Properties](https://doi.org/10.1023/A:1011254632723)。[作者机构摘要](https://cris.huji.ac.il/en/publications/model-checking-of-safety-properties-13/)明确给出通过有限坏前缀识别安全性质违规的思路。M2 应说明何种已发生事件不可恢复，以及为什么当前窗口和误差分母使前缀检查有效。仅有某一时刻的运行均方误差较大，不能直接判定最终均方误差超标。

**[已核验全文相关章节]** Maria-Florina Balcan、Christopher Seiler、Dravyansh Sharma，2024，[Accelerating ERM for Data-Driven Algorithm Design Using Output-Sensitive Techniques](https://papers.nips.cc/paper_files/paper/2024/hash/850d6cd6cca1398d9251e5ae870fad0e-Abstract-Conference.html)，NeurIPS。见[附录 I，第 25 至 26 页](https://papers.nips.cc/paper_files/paper/2024/file/850d6cd6cca1398d9251e5ae870fad0e-Paper-Conference.pdf#page=25)，引理 I.5、I.6。凝聚聚类的每段合并前缀对应精确参数集合，父域和下一步所有仿射比较的交仍为凸多面体。把“合并历史”换成“命令前缀”后归纳骨架相同。NPC 还须正确处理严格不等号、锁存动作和标量误差，半开区域不能一律当作闭多面体。

**[已核验全文相关章节]** Almir Mutapcic、Stephen Boyd，2009，[Cutting-Set Methods for Robust Convex Optimization with Pessimizing Oracles](https://doi.org/10.1080/10556780802712889)，见[作者全文](https://stanford.edu/~boyd/papers/pdf/prac_robust.pdf#page=5)第 3.1 至 3.2 节及割集算法。有限情景松弛给出最优值下界，寻找违例情景后扩充集合。M2 中只需用最大值的集合包含关系得到下界，适用于非凸不连续目标。不能据此沿用该文凸问题的收敛率或严格可行点构造。

**[已核验全文相关章节]** Alexey Ignatiev、Alessandro Previti、Mark Liffiton、João Marques-Silva，2015，[Smallest MUS Extraction with Minimal Hitting Set Dualization](https://doi.org/10.1007/978-3-319-23219-5_13)，CP。见[作者全文](https://alexeyignatiev.github.io/assets/pdf/iplms-cp15-preprint.pdf#page=3)算法 1 和命题 2。最小基数不可满足子集与最小击中集的对偶关系已有证明。把补集作为约束可直接串起 M2 的“最少几条轨迹足够”。论文以 CNF 公式表述，映射到实平面须按整条证据分组并准确处理严格边界。

**[已核验全文相关章节]** Guilherme D. da Fonseca，2023 年预印本，2026 年期刊版，[Convex Covering Using Collections of Convex Polygons and Set Cover](https://doi.org/10.57717/cgt.v5i4.77)。[原文图 6(a) 前的论证](https://cgt-journal.org/index.php/cgt/article/download/77/69#page=6)在一个有限候选多边形库中，对边界排列的各区域取见证点，把连续覆盖精确转成有限集合覆盖。文中为节约计算又用了近似见证集。M2 有严格平分边界，必须保留边、顶点或另证这些部分已自动覆盖。

**[已核验全文相关章节]** R. Browne、P. N. Kasthurirangan、J. S. B. Mitchell、V. Polishchuk，2023，[Constant-Factor Approximation Algorithms for Convex Cover and Hidden Set in a Simple Polygon](https://doi.org/10.1109/FOCS57990.2023.00083)，FOCS。[作者稿式 (1)](https://kprahlad.github.io/documents/cchs.pdf#page=2)使用每个允许的凸块至多包含一个隐藏点来给出覆盖数下界。注意这里仅借用计数原则。M2 的目标矩形本身凸，点之间可见，必须由实际工况与命令证明两点不能共享同一证据。几何论文的近似比不能转用于 NPC。

**[已核验讲义]** Thomas Rothvoss，2025，[Discrete Optimization，Lemma 66](https://sites.math.washington.edu/~rothvoss/409-winter-2025/DisOpt409-Winter2025.pdf#page=71)。矩阵每列的 1 在固定行序中连续则矩阵全幺模。固定 $q$ 的有限单轨迹区间库在原子区间及端点上具有此性质，故可通过整数性解释一维最少覆盖与最大互斥点数相等。此处不把教材视为历史首篇。该性质没有自动推广到二维多边形库或每个工况的多个区间之并。

### 1.3　最接近的电力电子工作

**[已核验全文相关章节] 最直接的工程基线。** P. Cortés、S. Kouro、B. La Rocca、R. Vargas、J. Rodríguez、J. I. León、S. Vázquez、L. G. Franquelo，2009，[Guidelines for Weighting Factors Design in Model Predictive Control of Power Converters and Drives](https://doi.org/10.1109/ICIT.2009.4939742)，ICIT。见[原文图 5、图 7 及 Results for voltage balancing](https://www.researchgate.net/publication/224453781_Guidelines_for_weighting_factors_design_in_Model_Predictive_Control_of_power_converters_and_drives)。三电平 NPC 的电容电压平衡权重先在 $10^{-4},10^{-2},1,10^2,10^4$ 试算，按电流 RMS 误差和电压失衡峰值缩至 $[10^{-4},10^{-2}]$，再试 $10^{-3}$。作者已使用分支定界这一名称，流程按仿真表现逐步收窄范围。其端点和中间样本不提供对所有未试内点的最坏性能下界。M2 必须明确给出区间中每一点为何可删，尤其要解释内部反例与同分端点。对照算法应复现这种粗扫加细化的选点逻辑，两篇工作的归一化不同，不能照搬权重数值。

**[已核验全文相关章节]** Mateja Novak、Tomislav Dragičević、Frede Blaabjerg，2019，[Weighting Factor Design Based on Artificial Neural Network for Finite Set MPC Operated 3L-NPC Converter](https://doi.org/10.1109/APEC.2019.8722062)，APEC。见[作者机构全文](https://vbn.aau.dk/ws/portalfiles/portal/315969528/APEC_paper_full.pdf#page=3)第 II 至 III 节。三项权重各在 0 至 5 取间距 0.5 的 11 点，共 1,331 组仿真，训练网络后寻找适应度最小值。适合对照所需仿真量和精度。其扫描域与目标不可直接用作本项目的无遗漏证明。

**[已核验全文相关章节]** P. Karamanakos、T. Geyer，2020，[Guidelines for the Design of Finite Control Set Model Predictive Controllers](https://doi.org/10.1109/TPEL.2019.2954357)，TPEL。[作者机构全文](https://trepo.tuni.fi/bitstream/handle/10024/215791/Guidelines_for_the_Design_of_Finite_Control_Set_Model_Predictive_Controllers.pdf?sequence=1)第 IV.B 节与 Design guideline 4 已建议将开关频率固定后专注跟踪性能。M2 的每个重叠窗口内离散开通总数上限与固定开关频率有不同约束含义。仅主张“给定开关条件下尽量降低误差”不足以构成首创。

**[已核验全文相关章节]** S. Alireza Davari、Vahab Nekoukar、Shirin Azadi、Freddy Flores-Bahamonde、Cristian Garcia、Jose Rodriguez，2023，[Discrete Optimization of Weighting Factor in Model Predictive Control of Induction Motor](https://doi.org/10.1109/OJIES.2023.3333873)，OJIES。见[原文图 3 至 5](https://ieeexplore.ieee.org/ielx7/8782706/8955964/10330016.pdf#page=5)。感应电机预测控制中，已依据候选电压矢量的评分变化和敏感区间选权重离散间隔。该文给出了从单拍排序边界确定步长的明确近邻，不能把这一思想单列为 M2 创新。这里每次试验的固定权重须跨工况和多拍评价。

**[已核验题录与公开摘要]** X. Zhang、Z. Ma、H. Niu、X. Wu、X. Cai、G. Lin，[Data-Driven Quantitative Multiobjective Finite-Control-Set Model Predictive Control for Three-Phase Three-Level NPC Inverters](https://doi.org/10.1109/TPEL.2025.3644891)，TPEL 41(6)，2026，9667–9679，见[作者题录](https://tongji.teacher.360eol.com/teacherBasic/preview?teacherId=14066)和[公开摘要](https://www.researchgate.net/publication/398800100_Data-Driven_Quantitative_Multi-Objective_Finite-Control-Set_Model_Predictive_Control_for_Three-Phase_Three-Level_NPC_Inverters)。两权重作为输入，两个滑窗内的平均开关频率和最大中点电压作为输出，建立紧格式动态线性化模型。该文直接触及相同拓扑和双权重需求。公开摘要重点在闭环调节，是否另有与 M2 完全等价的排除机制尚需逐式检查全文。不能仅凭摘要作不存在断言。

## 2　明确的数学归约

记 $\theta=(v,q)$，$q=10^6\lambda_{sw}$。固定有限工况集 $G$、初态和预历史。每条轨迹内电感固定，锁存状态随命令递推。按第二轮模型，权重只能通过命令影响状态、合法动作与实测性能。第 $k$ 拍指定动作 $a$ 对合法对手 $b$ 的比较为

$$
\Delta_{k,b}=(I_b-I_a)+v(Z_b-Z_a)+(q/600)(m_b-m_a).
$$

若平分时 $b$ 优先，就要求 $\Delta_{k,b}>0$，其余要求 $\Delta_{k,b}\ge 0$。给定工况 $\ell$ 的一条前缀 $\gamma$，所有比较的交记 $P_{\ell,\gamma}$。由首个分歧法，该域恰是产生该前缀的参数集。证明用的是精确实数模型。软件比较存在误差时，需要对这些条件做可靠内包，不能直接用边界的浮点近似。

令 $F_\ell$ 在任一硬约束失败时为无穷，否则为末窗电流均方误差，$F=\max_{\ell\in G}F_\ell$。合格基准值为 $U_0$。将初始工况看作有限的非确定分支，将每个命令前缀看作节点。由于固定前缀已确定物理状态，每条转移只需要上一组仿射判别。向任一硬失败前缀或 $F_\ell\ge U_0$ 的叶子加上“不能严格改善”标记。记这些节点为 $\mathcal B_\ell$，则

$$
\{\theta:F(\theta)\ge U_0\}
=\bigcup_{\ell\in G}\ \bigcup_{\gamma\in\mathcal B_\ell}P_{\ell,\gamma}.
$$

向右由某工况达到阈值得到，向左由实际前缀复现得到。**有限场景**保证最大值可取，换成连续工况上确界时应另证可取性。全树只是归约，实际取部分已证节点和其内包即可得到安全排除子集。该逻辑与可达性保持的已有逻辑一致。物理递推的系数可能含非有理值，不能直接宣称标准有理系数定时自动机软件已经替本项目完成证明。

若目标是保留所有并列最优点，比较应改为 $F_\ell>U$，其中 $U$ 是合格基准的可靠上界。若只有 $\underline F_\ell<U$ 且区间重叠，不能依靠显示小数相同判等。重放基准同一工况同一命令且该工况确为基准最坏时，可直接证明等号。改变损失、延时、窗口、外环或连续电感域均要复查这一层。

## 3　“最少三条”的四种说法

设 $D$ 为目标矩形，$P_i$ 为某一条工况和命令轨迹给出的有效排除域。第二轮 A、B、C 的顶点证书给出 $D\subseteq P_A\cup P_B\cup P_C$。证据数指局部下界证明中所用的轨迹。证明基准可行且得到全工况上界的成本另计。

|结论|充分证据|不能推出|
|---|---|---|
|三条足够|可靠内包的并覆盖整个 $D$|三条必要|
|该三条中任一条不可直接删除|每条有一个其余两条均覆盖不到的点|其他轨迹不能替换或压缩|
|有限库中最少三条|所有二元组均有漏点，或有三个见证点使每条库内证据至多覆盖其一|全体轨迹也需要三条|
|规定证明类别内最少三条|上述三点互斥对全体合法单轨迹证据成立，并有三条覆盖|若允许一条证据合并多个工况或动作，结论仍成立|

对于有限证据库，选取的集合 $T$ 覆盖 $D$ 当且仅当

$$
\theta\in D,\quad \bigwedge_{i\in T}(\theta\notin P_i)
\quad\text{不可满足}.
$$

因此最少证据问题可作为分组最小基数不可满足子集问题。对精确多边形，按所有边所在直线分割，分别取每个非空相对内部的代表点，须含二维开面、一维开边和零维顶点。各比较符号在一个相对内部恒定，故这组有限点可无损替代连续矩形覆盖判断。只验二维正面积区域会漏掉缝隙。

**检验全体单轨迹下界的简便条件。** 在 $D$ 内选三个点 $x_1,x_2,x_3$。对每对不同点及每个工况，严格证明至少有一点达不到排除阈值，或者两条完整命令历史不同。则单条完整命令证据不能同时覆盖任意两点。若允许提前终止，必须把历史比较截到足以判负的最短前缀，或另证明三点的所有工况均无硬失败且不会提前触发性能下界。用两个保守内包互不相交也不足以证明真实域互斥。此判据提供下界，不能由找不到三点推出两条足够。

**允许提前停止时的精确版本。** 对非空有限点集 $X\subseteq D$，记 $L_\ell(X)$ 为这些权重在工况 $\ell$ 下的最长共同命令前缀。令 $A_\ell(p)$ 表示前缀 $p$ 已发生可判定的硬失败，或固定分母下已经累积的非负误差达到阈值。这里统计所有截至当前已经发生的量，包含已确定的历史，且一次判负永不撤销。对仅使用这两类判负谓词的单工况单前缀证据，有

$$
\exists (\ell,p)\quad X\subseteq P_{\ell,p},\ A_\ell(p)
\iff
\exists \ell\quad A_\ell\bigl(L_\ell(X)\bigr).
$$

必要性来自任何能同时覆盖这些点的前缀都包含在最长共同前缀中，充分性取该最长前缀即可。这是精确对象的逻辑结论。用程序证明左侧为假时，必须用上界证明确实没到判负条件，不能把程序未找到判负证据当作反证。若允许对尚未发生的未来损失作额外估计，或先求几个命令分支的并再计为一条证据，需重新界定证明类别。

**固定开关码的一维对照。** 若固定 $q$ 后每一条可选证据是一个区间，全部端点和相邻端点之间的开区间可按顺序列为原子。每个原子成员关系恒定。贪心地取最左未覆盖原子，在包含它的所有区间中选覆盖到最靠右原子的那一条。若无区间可选，已知库不能覆盖。每次记下被选择的最左原子，它与下一次及以后记下的原子都不可能被同一条区间同时覆盖，否则本次能伸得更远。于是记下的原子数给出下界，所选区间数给出同数目的上界。此为常规覆盖算法，并可避免“连续实数不存在下一个最小点”的端点问题。若实际证据允许合并多段命令或多个工况，需重新验明其区间性。

## 4　可写进论文的边界和否决条件

1. 命令比较、坏域取并、按未决格点推进、最小覆盖对偶均作为已知工具。只有在明确给出模型、精度、时域、场景、载入格式、基准上界和证据类别后，才提出 NPC 特定实例结果。
2. 仅有无并列切换的有限前缀，一般就存在某个开邻域使每条命令保持。因此非严格局部最优本身可能只是分段常值。可检验的增量是给出跨越已知单轨迹边界的明确矩形，控制所需证据数，并独立核算收益。
3. 最小对照应包含单一最坏工况、所有已有排除域并集、任一未覆盖点和指定的边界提议。按相同新增回放、实际前缀步数和墙钟时间比较。区间增宽倍数、可写入格点数、实际省去的仿真次数必须分报。
4. 出现一个已宣称排除的参数点，经相同模型和完整工况复验证明可严格改善，即否决相应排除证书。改变模型后失败归入迁移证据。某项按未决边界选点策略若在同等成本下无独立收益，应保留证明、撤回提速主张。
5. 候选的对外表述可写为“在指定的三电平 NPC 有限工况模型中，通过少量带误差界的闭环命令证据，核验二维权重区域内不存在严格改善，并公开按工况重放的验证过程。”全球首创、连续全域最优、整机实时收益和最小性均须另证。

## 5　检索复核范围

公开检索覆盖英文论文和作者存档，补查中文文献线索。下表保留便于查新的检索词组。检索未提供付费引文网的完整向前、向后引用链。未能取得全文的研究只作正面方法对照。题名、原文、定理或图表均以上文各条为准。

|目标|可复检的词组|
|---|---|
|NPC 调权区间|three-level NPC, predictive control, weighting factor, branch and bound, switching frequency, sensitivity, tuning interval, 三电平中点电位权重取值范围|
|命令与性能保持|hybrid automata, inverse method, test coverage, reachability preservation, behavioral cartography, execution tree, output-sensitive|
|性能排除|counterexample-guided parameter synthesis, pessimizing oracle, robust optimization, bad prefix|
|少量证据|minimum convex cover, witness points, smallest MUS, minimum hitting set, consecutive ones, hidden set|
