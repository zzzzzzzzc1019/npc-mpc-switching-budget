# M2 双权重联合整定与最小修复的文献分界

本文只对照与三个命题直接相关的原文。M2 的数值取决于给定的三电平 NPC 降阶模型、固定初态及前史、一拍锁存、有限电感工况、开通滑窗和实际同分顺序。文献可以核对方法的来历，具体数值须由同一模型的计算证书支持。

## 一　单独调整任一权重，能否达到联合调整的效果

**三电平 NPC 已有联合整定。** M. Novak、T. Dragičević、F. Blaabjerg（2019），[Weighting Factor Design Based on Artificial Neural Network for Finite Set MPC Operated 3L-NPC Converter](https://doi.org/10.1109/APEC.2019.8722062)，APEC。[原文第 II 至 IV 节及图 4](https://vbn.aau.dk/ws/portalfiles/portal/315969528/APEC_paper_full.pdf#page=3)在三电平 NPC 输出电压控制中联合扫描三项权重，用 1,331 组仿真训练性能模型，再按适应度选取权重。由此可见，多权重组合搜索已有直接工程先例。代理模型的最优值没有排尽实际闭环的整条连续权重轴。

**分步调节遇到冲突后回调前一项，也有实验先例。** M. Novak、H. Xie、T. Dragičević、F. Wang、J. Rodríguez、F. Blaabjerg（2021），[Optimal Cost Function Parameter Design in Predictive Torque Control Using Artificial Neural Networks](https://doi.org/10.1109/TIE.2020.3009607)，IEEE TIE。[原文第 IV.A 节](https://vbn.aau.dk/ws/files/337071280/ALL_19_TIE_3611_1_.pdf)在感应电机转矩控制对照中先固定开关权重为零，选出磁链权重 15。随后试调开关权重未得到 2.5 kHz 目标，改用磁链权重 10 并重调后得到 2.51 kHz。该对照说明有限试点下的冲突。它未将某次搜索失败升级为对所有非负实权重的不可达判断。

**逐坐标最优仍可联合改善，已有数学反例。** J. Friedman、T. Hastie、H. Höfling、R. Tibshirani（2007），[Pathwise Coordinate Optimization](https://doi.org/10.1214/07-AOAS131)，The Annals of Applied Statistics。[原文图 4](https://web.stanford.edu/~hastie/Papers/pathwise.pdf)固定融合套索问题中的其余坐标，两个待调坐标分别最小化会停在 $(-0.69,-0.69)$，联合最小值位于 $(-1.05,-1.05)$ 附近。严格凸目标在不可微处也会出现这种现象。

**M2 须额外证明的事实。** 记 $v=\lambda_v$、$q=10^6\lambda_{sw}$，以 $F_G$ 表示有限工况最坏电流均方误差，任何硬约束违规时取无穷。对基准 $B=(v_B,q_B)$、候选 $C$ 和同一工况集 $G$，两轴判据可写为

$$
F_G(C)\le T,\qquad
\forall v\ge0,\quad F_G(v,q_B)>T,\qquad
\forall q\ge0,\quad F_G(v_B,q)>T.
$$

这说明从 $B$ 出发单改任一权重都达不到 $C$ 的水平。若要断言单坐标严格下降无法启动，还须分别证明所述定义域内两轴目标都不低于 $F_G(B)$。整数码轴的证明不能直接用于连续轴。两轴判据也不能排除先走并列点再改另一项的算法，或证明 $C$ 在二维域最优。

## 二　反例出现后，如何定义最小改动

**最小修复并保留旧有保证。** U. Santa Cruz、J. Ferlez、Y. Shoukry（2022），[Safe-by-Repair](https://doi.org/10.1109/CDC51059.2022.9993239)，IEEE CDC。[2021 年作者稿 Problem 1(i)–(v)](https://arxiv.org/pdf/2104.02788#page=3)针对离散时间输入仿射系统，在指定神经控制器结构中限制可改的线性层，要求修复一项反例、维持原安全集的有限时域保证，并最小化参数变化。文中反例修复检查下一步，既有安全集检查指定时域。M2 对新增工况及原工况都须检查完整验收时域。

**从连续允许域选择改动最小的整数参数。** J. Bendík、A. Sencan、E. Aydin Gol、I. Černá（2022），[Timed Automata Robustness Analysis via Model Checking](https://lmcs.episciences.org/9864/pdf#page=19)，LMCS。[第 6.2 至 6.3 节](https://lmcs.episciences.org/9864/pdf#page=19)固定待放松的时钟约束，先综合目标可达的参数集合，再在其非负整数点上最小化总改动。作者区分了特定路径最小和考虑所有路径的最小。该文的量词是存在到达目标的路径。M2 要求同一个恒定码通过所有指定工况，且该码在各拍共同作用。

**补入违规工况。** A. Mutapcic、S. Boyd（2009），[Cutting-Set Methods for Robust Convex Optimization with Pessimizing Oracles](https://doi.org/10.1080/10556780802712889)，Optimization Methods and Software。[原文第 3.1、5.3.1 节](https://stanford.edu/~boyd/papers/pdf/prac_robust.pdf)讨论有限情景松弛与逐次引入违规参数。M2 能直接采用场景增多使可行集缩小的包含关系。其闭环切换使目标不连续，不能套用该文在凸性等假设下的收敛保证。补入一个反例并不等于已找出连续域最坏工况。

## 三　同分时选谁，为什么会改变能否取到最小值

**确定性同分裁决。** M. L. Levent、M. Z. Konyar（2026），[Causal Alignment, Reference Prediction and Exact Residual Structure in Observer-Based Model-Free Predictive Current Control of Induction Motor Drives](https://doi.org/10.3390/math14234523)，Mathematics。[原文式 (11) 与命题 7](https://www.mdpi.com/2227-7390/14/23/4523)对八个候选按编号扫描，仅在代价严格下降时更换当前选择，证明一个冗余零矢量永远不会被选中。该例没有开关惩罚。M2 中两候选的开通数可以不同，恰在某个权重打平。需要追踪平分时选出的命令及其后续闭环窗口。

**开界和闭界须与下确界一起记录。** É. André、V. Bloemen、L. Petrucci、J. van de Pol（2019），[Minimal-Time Synthesis for Parametric Timed Automata](https://doi.org/10.1007/978-3-030-17465-1_12)，TACAS。[原文脚注 3、GetMin 定义、第 4 节算法 1 和例 2](https://ris.utwente.nl/ws/files/167913617/Andr_2019_Chapter_Minimal_TimeSynthesisForParame.pdf)用参数投影的下确界与一个开闭标志来区分能否取到。例 2 先发现 $p_1>2$ 的路径，又找到允许 $p_1=2$ 的路径。可选路径取并，新增路径能使同一个下确界变成可取。一般参数化定时自动机上的算法只在终止时给出相应结果。

**M2 的工况扩充方向相反。** 固定 $v$ 和原码 $q_0$，令 $Q_G$ 为通过 $G$ 内所有硬约束的非负实码集合。定义

$$
d_{\mathbb R}(G)=\inf_{q\in Q_G}|q-q_0|,\qquad
d_{\mathbb Z}(G)=\min_{q\in Q_G\cap\mathbb Z}|q-q_0|.
$$

上式默认相应可行集非空。加入必须验收的电感比 $\ell'$ 后，$G'=G\cup\{\ell'\}$，于是 $Q_{G'}=Q_G\cap Q_{\{\ell'\}}$。若原实数距离未取到，而扩大工况后有最小值，则必有 $d_{\mathbb R}(G')>d_{\mathbb R}(G)$。否则新最小点属于旧集合且实现旧下确界，矛盾。这个推论只用集合包含关系。

读具体证书时应分开核对两件事。

1. 若旧边界 $\alpha$ 处实际选择违规轨迹，右侧可任意逼近合格点，新增工况控制的边界 $\beta$ 处实际选择合格轨迹，则开闭变化必须由各自的同分裁决和其余工况复核支持。判定全局最小距离还须排尽原码两侧更近的候选。
2. 固定 $v=1.063$ 和原码 $q_0=7368$。若 $7411<\alpha<7412<\beta<7413$，这两个边界均非整数。整数最小修复由 $+44$ 变为 $+45$ 还需证明 $7412$ 在原集通过而在新集失效、$7413$ 在新集通过，并排除所有距离更小的候选。若要断言修复方向唯一，还须排除另一侧等距离的码。整数跳变源于边界跨过可写入码 $7412$，仅改变这两个非整数端点的开闭不会改变相应的整数集合。

因此，值得报告的内容是同一 NPC 判决方程下，整条坐标轴的排除、固定码的全工况验收、临界同分动作及后续违规窗口如何共同支持结论。粗网格上的联合改善、加密网格上的最小修复、再加入一个网格外工况后的修复，分别对应三个工况集合。它们不能合并为一次连续电感范围最优性证明。
