# M2 的最少前缀证书数为何从三条变为一条

**改变的是待证门槛。** 在同一个二维权重区域内，证明精确局部最优值需要三条证书。有了更优的区外合格点后，要证明旧区域内没有权重胜过该点，一条证书就够。这个计数既不减少验收用的 6,001 个指定电感比，也不等于端到端仿真次数。

## 计数对象

一条证书 $c=(g,p)$ 指一个固定工况 $g$ 和一条指定的闭环命令前缀 $p$。它覆盖产生该前缀的权重域 $P_c$。前缀已有开通或差压硬失败时，记 $b_c=+\infty$。否则 $b_c$ 是已确认的计分误差平方和除以完整分母 6,000。完整轨迹也可作为前缀。三条覆盖所用的三条轨迹均满足各自工况的硬约束，作用是证明电流误差下界。

$$
h_R(T)=\min\left\{|C|:\ R\subseteq\bigcup_{c\in C}P_c,\quad b_c\ge T\ \text{对每个 }c\in C\right\}.
$$

固定模型、工况集和区域 $R$ 时，降低 $T$ 会增加可选证书，故 $h_R(T)$ 不会上升。这一单调性本身不能推出具体跃迁数值。

## 与已有研究逐项对照

下表按原文实际核查的章节标注证据层级。跨领域工作仅用于辨认逻辑重合。

|原文和核验层级|已有结果及其与本题的分界|
|---|---|
|[J. Kurtz，2026，Bounding the optimal number of policies for robust K-Adaptability](https://doi.org/10.1007/s10107-026-02329-1)　已核验[作者稿](https://optimization-online.org/wp-content/uploads/2024/09/main-3.pdf)第 5.1、5.2 节|在有限不确定集、无第一阶段选择时，达到完全可调最优值所需的最少策略数可转成集合覆盖。这是与本题最接近的抽象先例。|
|[S. Garatti、M. C. Campi，2024 在线版，Non-convex scenario optimization](https://marco-campi.unibs.it/pdf-pszip/2023-Nonconvex-MP.pdf#page=4)　已核验正文定义 1|最小支持列表要求保留同一个决策解。M2 只要求整个区域满足一个下界，同一电感比下不同命令前缀可以分别计数。|
|[H. Heitsch、W. Römisch，2003，Scenario Reduction Algorithms in Stochastic Programming](https://www2.mathematik.hu-berlin.de/~romisch/papers/HeRo03COAP.pdf)　已核验摘要及问题定义|按概率距离以较少情景逼近原分布。M2 对固定工况取最坏值，不给电感比分配概率。|
|[É. André、G. Lipari、H. G. Nguyen、Y. Sun，2015，Reachability Preservation Based Parameter Synthesis for Timed Automata](https://www.loria.science/andre/documents/reachability-preservation-based-parameter-synthesis-for-timed-automata.pdf#page=9)　已核验算法 1 第 9 行和定理 2、3|坏状态的参数投影可以取并，提前结束仍能保留已找到的有效坏区。该结果不计算证明同一性能门槛最少需要几条 NPC 前缀。|
|[O. Kupferman、G. Vardi，2015，On Relative and Probabilistic Finite Counterability](https://drops.dagstuhl.de/storage/00lipics/lipics-vol041-csl2015/LIPIcs.CSL.2015.175/LIPIcs.CSL.2015.175.pdf#page=11)　已核验定理 11|讨论最短坏前缀的长度。M2 为判断若干权重点能否共用一条证据，检查该工况的最长共同前缀，因为 $b_c$ 沿延伸不下降。这里最小化的是条数。|
|[T. Han、J.-P. Katoen、B. Damman，2009，Counterexample Generation in Probabilistic Model Checking](https://ris.utwente.nl/ws/files/6871687/IEEE_TSE_35_2_2009_Han.pdf#page=4)　已核验定义 3 至 7|已有达到反例概率要求的最少路径数。M2 要求每个权重点至少有一条适用证书单独达到阈值，不能把不同路径的误差相加。|
|[M. Gläser、M. E. Pfetsch，2024，On computing small variable disjunction branch-and-bound trees](https://doi.org/10.1007/s10107-023-01968-y)　已核验[正文](https://tuprints.ulb.tu-darmstadt.de/bitstreams/bd2dd866-970f-420c-99b5-b9b56e6f7f1a/download#page=8)命题 2|对无整数点多面体，用不能由同一叶排除的点给出分支定界叶数下界。M2 的证书允许重叠，点的互斥性须由所有指定工况的共同命令和计分证明。|

## 为什么集合覆盖先例直接相关

有限时域、有限工况和有限动作使可用前缀总数有限。将 $R$ 内被完全相同一组前缀覆盖的权重归为一类，得到有限集合 $X$，平分边界也须归类。令 $r(c,x)$ 在证书 $c$ 适用于整类 $x$ 时取 $b_c$，否则取 $-\infty$。则

$$
h_R(T)\le j
\quad\Longleftrightarrow\quad
\max_{c_1,\ldots,c_j}\min_{x\in X}\max_{i\le j} r(c_i,x)\ge T.
$$

允许重复证书。将有限个含无穷端点的得分按相反次序编码为有限损失等级，便得到 Kurtz 所讨论的最小化、最大化、再最小化结构。映射中的“策略”是一条前缀证书，“情景”是一类待覆盖的权重。电感比已包含在证书中。这个归约不保证枚举所有类别足够快，也不能把一般问题的复杂度下界直接移给 NPC。

## 实例可支持的结论

在本实例的 D2 降阶模型中，取连续坐标 $(v,q)=(\lambda_v,10^6\lambda_{sw})$，令 $R_0=[1.046755,1.050133]\times[7422,7424]$，$R_1=[1.046755,1.050169]\times[7421.436,7424.8]$。令 $F_\ell$ 为单一电感比下的硬约束计分，$F=\max_\ell F_\ell$。取 $L=(1.046755,7422)$、$B=(1.05,7423)$，定义 $t_1=F_{0.7035}(L)$、$t_2=F_{0.7006}(B)$、$t_3=F_{0.7048}(B)$。

对 $R_0\subseteq R\subseteq R_1$，按配套计算记录的真值 $t_1<t_2<t_3$，门槛依次落在 $[0,t_1]$、$(t_1,t_2]$、$(t_2,t_3]$ 时最少需要 1、2、3 条，超过 $t_3$ 无法覆盖。充分性来自完整的凸多边形覆盖。必要性来自对角点、六个指定权重点的共同前缀阻断和区域内的合格点。若各个顶点分属多条不同证书，仅凭顶点覆盖不能保证内部无缝。

应报告的具体证据是同一区域的三个临界值、端点归属及每一级的上下界如何相合。若新合格点上界 $U<t_1$，既有一条证书可推出 $F\ge t_1>U$。若 $U=t_1$，这一条只能排除严格改善，不能排除并列。若改用更强的未来误差界、允许跨工况合并、或将分叉后的多条命令计作一条，最少条数须重新证明。
