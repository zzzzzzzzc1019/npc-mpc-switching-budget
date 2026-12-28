# 保留哪些性能信息，决定哪些工况可以删除

设 $P$ 为固定权重矩形，$G$ 为有限验收工况集，$\theta=(v,q)$。工况 $e$ 的闭环损失 $F_e$ 在硬约束失败时取 $+\infty$。对非空的 $S\subseteq G$，令 $F_S=\max_{e\in S}F_e$，$F=F_G$。固定 $C=\min_P F<T<\infty$，其中 $T$ 是基准点的全工况损失。删减后沿用这两个数。本文只对照定义和证明方式，具体个数须由全工况覆盖和独立见证核验。

## 四种要求

删去工况只能降低或保持最坏损失。由 $F_S\le F$ 可得下表。对右栏的每个 $\theta$，只需 $S$ 命中至少一个满足条件的工况，不同点可以由不同工况负责。

| 保留对象 | 对 $S$ 的充要条件 |
|---|---|
| 最优值 $C$ | 对所有 $\theta\in P$，有 $e\in S$ 使 $F_e(\theta)\ge C$。 |
| 严格改进集 $\{F<T\}$ | 在 $F(\theta)\ge T$ 的每一点，有 $e\in S$ 使 $F_e(\theta)\ge T$。 |
| 固定阈值的次水平集 $\{F\le C\}$ | 在 $F(\theta)>C$ 的每一点，有 $e\in S$ 使 $F_e(\theta)>C$。 |
| 截断函数 $\min(F,T)$ | 对所有 $\theta\in P$，有 $e\in S$ 使 $F_e(\theta)\ge\min(F(\theta),T)$。 |

第一行还用到全域最优点处 $F_S\le C$。第三行允许某个原最优点的损失降至 $C$ 以下。若要求重算后同时保留原最优值和全部最优解，必须且只需第一、三行同时成立。第四行蕴含前三行，仍无法区分 $T$ 以上的性能损失与硬失败。表中顺序不代表最少数量必然逐行递增。

若完整截断函数仅取 $C<D<T$ 三个值，则第四行等价于同时保持三个严格次水平集 $\{F<C\}$、$\{F<D\}$、$\{F<T\}$。逐点取该点的原截断值作门槛，保持严格次水平集就禁止该点下降。反向由截断相等直接得到。注意删减后可能产生介于 $C$ 与 $D$ 之间的新值，因此一般不能把第二个集合的检查换成 $\{F\le C\}$。

## 最接近的先例

以下均核对了所列原文。

| 文献 | 可直接借用的概念与适用边界 |
|---|---|
| G. C. Calafiore，2010，[Random Convex Programs，定义 2.1、2.6、2.9](https://staff.polito.it/giuseppe.calafiore/Documenti/Papers/SIAM%20published%20version.pdf#page=5) | 将每个工况写成 $F_e(\theta)\le t$ 后最小化 $t$。第一行对应保持最优值的 invariant constraint set，基数最小者对应 essential constraint set。原文设凸性及解的唯一性，相关规模界不能直接套到 NPC 闭环。 |
| X. Geng、L. Xie、M. S. Modarresi，2020 年第 4 版，[Computing Essential Sets for Convex and Non-convex Scenario Problems，定义 5 至 8](https://arxiv.org/pdf/1910.07672v4#page=4) | 区分指定算法所得目标值不变、最小基数、单个支持工况和不可继续删除。这里以数学最优值及整片权重域作比较，未引入随机抽样保证。 |
| J. Telgen，1982，[Minimal Representation of Convex Polyhedral Sets，定义 2.1、2.2](https://ris.utwente.nl/ws/portalfiles/portal/132951467/Telgen1982minimal.pdf#page=3) | 删约束后可行集相同是冗余判据。第二、三行分别检查严格和非严格门槛。NPC 删除单位是一整个工况，内含多条命令分支，不能把工况数解释为多面体面数。 |
| A. Tsiamis、P. Maragos，2019 年第 3 版，[Sparsity in Max-Plus Algebra and Systems，式 (9)、定理 1](https://arxiv.org/pdf/1801.09850v3#page=8) | 最稀疏的精确最大加法方程解等价于最小集合覆盖。下文给出直接对应，因此不以最小覆盖本身作为贡献。 |
| B. Zeng，2011，[两阶段鲁棒优化工作稿，Primal Cut Algorithm 第 2 至 4 步](https://optimization-online.org/wp-content/uploads/2011/06/3065.pdf#page=4) | 根据当前解调用最坏工况子问题，更新上下界、补充约束与变量。达到停止间隙仅针对优化目标，不能据此认定所用工况最少，或每个权重点的截断损失都已保留。 |

## 什么才算最小性证明

按右栏中能提供见证的工况集合是否相同，对所需权重点分类，等号边界按实际裁决归类。有限工况只产生有限种集合。以类别为行、工况为列，能见证记 $A_{ie}=0$，否则记 $-1$。删去没有零的列后，每列的主解分量 $\min_i(0-A_{ie})$ 恰为零。故上引最大加法定理中的 $\max_e(A_{ie}+x_e)=0$ 可用入选列取 $x_e=0$、其余取 $-\infty$ 实现，最少入选列数即最小覆盖数。若无需覆盖任何点，约定非空子集时任取一项即可。

给定候选子集，先证其覆盖全部所需点。再为其中每项找一个在**完整工况集**中只有它能见证的点，就能证明每项必选，进而证明最小性和唯一性。若只在候选子集内独占，则仅证不可继续删除。验证严格改进集时其余工况低于 $T$ 已足够，验证固定 $C$ 的次水平集却要求其余工况均不超过 $C$，见证不能直接混用。

本例值得单列的是如何从 NPC 的命令分差、同分顺序与后续计分同时验证上述四种要求。工况数不同于命令前缀条数，也不能直接折算为筛选阶段节省的仿真次数。
