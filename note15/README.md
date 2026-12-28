# 研究札记 15　从电路约束确定三电平 NPC 的权重范围、写入步长和最小修正

**Weight ranges, quantization and minimum feasible repairs for finite-scenario NPC predictive control**

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [项目首页](../README.md) · [M2 原报告](../M2/README.md) · [早期反例与实验](../M2-extension/README.md)

**研究问题**　给定电路与初态，如何根据电流跟踪要求、中点差压限制及开通预算决定两项权重的搜索域？若只能写入离散码，怎样判断步长是否漏解？新增一个电感工况使原参数超预算时，至少要改多少？

**Abstract.** We study a deterministic reduced model of a three-level neutral-point-clamped rectifier with a one-sample command delay. On a finite inductance set we enclose the nonnegative weight domain, certify complete coordinate minimizers and derive a four-level worst-case loss over a small two-dimensional rectangle. Keeping the optimal value, improving set, optimal sublevel and full loss requires different scenario subsets. After nested refinements of the inductance set, the closest feasible integer switching code changes even when the real repair distance stays constant. The results concern specified snapshots, finite scenarios and write resolutions. They do not certify continuous uncertainty, global optimality on the full plane or hardware performance.

## 先读结论

|要作的决定|可复核的答案|证据|
|---|---|---|
|第一次搜索从哪里开始|先用首拍差压及候选评分计算上界，再按共同命令前缀删除不可能合格的部分。旧 25 行试验的 421815 对候选经 51 次决策过滤后剩 346688 对|[域生成](lower/README.md) · [无界区排除](tail/README.md)|
|固定开关权重 0.007368 后，中点权重需要多细|6001 个工况下，最优区间左闭右开，写入到百万分之一有 723 个并列最优码。步长 0.001 可取 1.063，步长 0.01 会全漏|[全轴排除](cuts/switch.md) · [端点与取等](cuts/README.md)|
|能否分别调好两个权重后直接写入|有一个点在任一可写坐标轴上均不能严格改进，联合移动后却可严格优于原点两条连续单轴的最优值|[中点权重](tube/README.md) · [开关权重](qtube/README.md) · [联合判据](strip/README.md)|
|怎样证明一片区域不用再试|用同一命令前缀上的硬约束失败或最坏误差下界。目标门槛改变时，原矩形所需的最少下界证书可从三张降为一张|[最少证书](confirm/README.md) · [更低的域外参照值](verifynew/README.md)|
|工况增加时最少改几码|固定 $v=1.063$，从 7368 出发，五个嵌套集合的最近合格整数码为 7412、7413、7414、7415、7422|[七段排除](repairproof/README.md) · [舍入反例](third/README.md) · [最终合并](check7/README.md)|

## 1　口径与最优性的范围

用 [固定初态及 30 拍历史](../note6/seed.json) 和 [D2 降阶方程](../note12/model.md)。每次运行固定实际电感比 $\ell=L/L_0$，预测器始终按标称电感计算。$G_d$ 是 $[0.7,1.3]$ 上步距为 $10^{-d}$ 的等间隔网格，含两端。$G_4$ 有 6001 个工况。每次运行固定一对非负参数

$$
v=\lambda_v,\qquad q=10^6\lambda_{sw}.
$$

命令号按三相电平的字典序排列，同分取编号较小者。只允许相邻换级。$m$ 为从锁存命令变到候选命令的开通次数，取 0 到 3。原归一化评分乘 $10^4$ 后为

$$
J_a=I_a+vZ_a+qm_a/600,\quad
I_a=\|\widehat i_{k+2}(a)-i^{\rm ref}_{k+2}\|_2^2,\quad
Z_a=(\widehat{\Delta V}_{k+2}(a))^2.
$$

$k=30,\ldots,3999$ 共 3970 个新决策，命令滞后一拍施加。连同已知历史，4000 次开通计数产生 2001 个相互重叠的 2000 拍窗口，每窗不得超过 1777 次。上下电容压差绝对值峰值限为 8 V。两个限值都是这个项目的验收条件。每个工况只要违反任一硬条件，损失就取正无穷。否则，使用最后 2000 次决策对应的实际三相电流跟踪误差平方和除以 6000，得 $F_\ell$，单位为 $\mathrm A^2$。定义

$$
F_G(v,q)=\max_{\ell\in G}F_\ell(v,q).
$$

报告电流时取平方根。称某点最优，必须同时给出 $G$、允许的权重域和写入网格。此前 601 点、95025 对权重的结果只在当时的定义域内成立。最近合格修正使用不同的目标函数，见第 4 节。

## 2　怎样产生搜索范围和下一次试验点

一旦锁定一条命令历史，候选分差在两权重上是仿射的。为保持动作 $a$，对所有竞争动作 $b$ 检查

$$
600(I_b-I_a)+600v(Z_b-Z_a)+(m_b-m_a)q
\begin{cases}
>0,& b<a,\\
\ge0,& b>a .
\end{cases}
$$

按拍归纳，前缀内相同的命令、初态及外部激励产生相同的状态。给定这一前缀，窗口已经超额、差压已经越限，或累计平方误差除以最终固定分母已大于当前合格上界，均能排除相应参数。**数值外包可能重叠**，若一处参数仍有未排除的竞争分支，不能仅用其中一条失败叶判负。

标称工况的首窗和差压已排除 $0\le v\le0.001$。再要求标称工况 RMSE 不超过 2.27 A，或同一个优化问题已有符合这一上界的合格解，便可排除 $v\ge10^6$。对 $G_4$ 的最优权重，得到

$$
\begin{aligned}
0.001&<v<10^6,\\
0&\le q\le\min\{3427+15264v,\ 1140+20264v,\\
&\hspace{55pt}\max(4257+14018v,-13335+15264v)\}.
\end{aligned}
$$

这是有限但仍很宽的必要外包。求解时优先保留不相连的区间。若固定另一个参数，在格点 $a+nh$ 上对每个严格排除区间跳到相邻未覆盖码。若要判定一个闭的最优区间 $[l,r]$ 是否被给定网格命中，则验算

$$
\left\lceil (l-a)/h\right\rceil\le \left\lfloor(r-a)/h\right\rfloor.
$$

开端点取等时去掉相应格点。只有在已证实可取等的区间上，命中才有保优含义。改变归一化、初态、时序、场景、评分裁决或实际控制器精度后应重新求边界。

## 3　联合写入到底增加了什么

在 $G_4$ 上令 $B=(1.05,7423)$。固定 $q=7423$ 时，[全非负中点轴](axis/README.md)的并列最优集包含 901 个百万分位码。固定 $v=1.05$ 时，[全非负开关轴](qaxis/README.md)的唯一整数最优是 7423，实数最优区间约为 $[7392.1511084,7392.7041924]$。直接写 7392，性能反而变差。

从前述 901 码中取中间值 1.049945，再配 7392，最坏均方误差降到约 5.120208，低于单独改变任一坐标能达到的 5.121439 和 5.131853。相对较好的连续单轴，RMSE 只改善约 0.272 mA。其主要意义在于单轴判停会错过联合改进。

![两权重平面上的四档最坏均方误差](strip/plane.svg)

[分区证明](strip/README.md)在 $[1.049899,1.05]\times[7392,7392.705]$ 上给出完整损失。实数域上保持最优值、严格改进集、给定最优水平的次水平集及整个损失，最少分别需要 1、2、3、4 个工况。在 $10^6v,q$ 均为整数时，相应计数变为 1、2、2、3。确定这些最少数量用到了全部 6001 个工况。不能将它们折算成搜索所需的仿真次数。

$G_4$ 上还有一个更好的合格点 $(1.063,7368)$，最坏 RMSE 约 2.257844 A，最大开通数 1776。固定 7368 后已得到完整的最优中点权重集。**仍未证明整个非负双权重平面的最优解。**

## 4　把反例反馈给选权过程

电感比 1.29567 的一个[失败前缀](cuts/obstruction.py)就排除了图示矩形和更大的邻域。另一个合格点 $(1.063,7368)$ 在 $G_5$ 中有 18 个失败点。仅在 $[1.051,1.075]$ 内改动中点权重[无法恢复可行性](vfail/README.md)。

保持 $v=1.063$，以恢复硬约束为目的，分别求实数、整数与十分之一码中距离 7368 最近的开关码。在 $G_6$ 上最近整数为 7415。再将局部 810 个新点加入，7415 失效。在新的 600811 点上，最近整数为 7422，最近十分之一码为 7416.4。实数修正距离下确界约 48.378632，但临界点按同分规则恰好超预算，故不能取得。完整的双向排除、合格见证及原始判决见[修正表](check7/README.md)。

**工程限制**　最近修复只回答最少改多少才能恢复资格。同等预算下若要选择电流误差最低的参数，还需在合格集合中比较。局部补点用于主动寻找失败，不代表连续电感区间已认证。所有数值均来自降阶模型。未将整机原始波形、私人路径或 MATLAB 模型置入本记录。

## 5　复核与查新

下载整个仓库以保留 note6、note11 和 note15 的相对路径。Python 3.10 以上，保留断言。完整重建中的 C# 代码使用 PowerShell 7 的 Add-Type。先在本目录运行

~~~text
python -B test.py
~~~

这只校验[文件清单](SHA256SUMS)、少量关键重算与摘要拼接。文本换行在校验前归一为 LF。逐目录复核应在独立的可写副本中进行，有些生成脚本会重写对应的派生表。完整计算应先查[误差模型](confirm/arithmetic.md)，再按各子目录的指令重建轨迹。特别是 [600001 点重算](mesh/README.md) 和 [局部补点](check7/README.md)，快速核对摘要不能代替逐点重放。

已有工作涉及[行为保持与坏域合并](lit/README.md)、[最小改动问题](lit/prior2.md)、[证书门槛](lit/prior3.md)、[坐标选择与舍入](lit/prior4.md)、[工况覆盖](lit/prior5.md)和[离散权重与量化修正](lit/prior6.md)。本记录的贡献候选是把实际同分规则、可写精度、目标相关的最少工况数和整窗失败前缀落实为同一 NPC 闭环的可检验证据。公开检索无法证明全球首创，尚未经同行评审。
