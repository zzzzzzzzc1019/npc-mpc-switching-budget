# 文献对照与待核验命题

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · 2026-12-21 · [理论稿](05-budget-geometry.md) · [区间证书](06-npc-certificates.md) · [首版书目](04-references.md)

## 检索结论

在本次公开检索所核对的资料中，尚未定位到同一门限规则下同时给出**单分支精确系数、有限场景交集的可达上界、共同二维仿射分支构造**的直接先例。本文公开这三者的联系供复核。检索未能证明历史优先性。数字和、借位计数、参数分区、非扩张分支及区间交集各自都有成熟的数学背景。

控制侧可复查的结果包括同一名义 20 ms 初始窗的两个计数口径各至少七个分支，以及连续电感域的五拍精确差距。它们检验指定模型，不替代独立实验。所列文献也不构成对本稿证明的背书。

## 分界表

|核对对象|已有内容|本稿仍须单独证明的部分|
|---|---|---|
|Balcan、Dick、Sandholm、Vitercik，2018，[Learning to Branch](https://proceedings.mlr.press/v80/balcan18a.html)，[补充材料，引理 3.4](https://proceedings.mlr.press/v80/balcan18a/balcan18a-supp.pdf)|路径依赖评分下，把标量混合参数分割成生成相同搜索树的区间|按累计数字和进行二值化后，计算可行段数及其有限交集极值|
|Xu、Nguyen、Tirthapura，2018，[Onion Curve](https://arxiv.org/abs/1801.07399)|通过线性排列中查询集合的连续段评价聚集程度|本稿固定降字典序，查询集为数字和下水平集。四进制数字和与非零位数不同|
|Kruglikov、Rypdal，2006，[A piece-wise affine contracting map with positive entropy](https://doi.org/10.3934/dcds.2006.16.393)|分段收缩与整体复杂性可以并存|这里计数的是容差轴上的有限窗分支。不能据此宣称得到新的拓扑熵结论|
|Basu、Parida，2024 预印本，[Bounds on the realizations of zero-nonzero patterns and sign conditions of polynomials restricted to varieties and applications](https://arxiv.org/abs/2411.11729)|代数簇上多项式符号模式的界可以利用内在维数|应用前需控制闭环生成的多项式数量和次数。只有状态维数固定还不够|
|Karamanakos、Geyer，2020，[Guidelines for the Design of Finite Control Set Model Predictive Controllers](https://doi.org/10.1109/TPEL.2019.2954357)|FCS-MPC 设计、权重整定与非单调折中曲面的讨论|固定完整模型、初态及容差规则，证明指定预算下的多个互相分离的可行段|
|Zhang、Ma、Niu、Wu、Cai、Lin，2026 卷期，[Data-Driven Quantitative Multiobjective FCS-MPC for Three-Phase Three-Level NPC Inverters](https://doi.org/10.1109/TPEL.2025.3644891)|以滑窗频率及中点电位指标建立数据驱动权重调节关系|本文记录固定容差策略在对齐窗口的整数开通计数。没有比较两种控制器的综合优劣|
|Li、Shapiro，2025，[Rectangularity and Duality of Distributionally Robust Markov Decision Processes](https://doi.org/10.1007/s10107-025-02297-y)|静态与博弈式不确定模型、矩形性及对偶关系|固定 NPC 策略的单个未知电感与逐拍参数放宽下的有限窗精确计数|
|Huang、Luo、Bak、Sun，2025，[Reachability analysis for linear systems with uncertain parameters using polynomial zonotopes](https://doi.org/10.1016/j.nahs.2024.101571)|含不确定参数系统的可达集传播及非凸性表示|本例采用整数区间外包、候选筛选与有限分盒，没有证明优于一般可达性算法|

## 查新记录与限制

检索通过公开网页索引、arXiv、PMLR、IEEE 题录、出版社或机构页面进行。核对深度包括公开摘要、方法片段及可访问的引理，未系统穷举各数据库和所有语种的全文，未完成 MathSciNet、zbMATH 全库引文追踪。英文查询按以下词组组合。

- 参数分区与计数。用 parametric decision tree、piecewise constant、lexicographic order、sum of digits、number of runs、clustering number 和 Hamming weight。
- 动力学。用 piecewise affine、non-expanding、positive entropy 和 parameter complexity。
- 控制与不确定性。用 finite control set MPC switching frequency、NPC weighting factors、nonmonotone、static dynamic uncertainty rectangularity 和 fixed time-varying parameter reachability。

欢迎提供给出以下任一结果的论文、书籍习题、预印本或已知等价命题，尤其欢迎带有定理编号或页码的资料。

1. 降字典序下有界数字和子水平集的连续段精确公式。
2. 共同的二维分段仿射规则仅改变有限多个初态，即达到 $1+p(R-1)$ 的构造。
3. 在三电平 NPC 的物理评分约束下，比抽象界更强的可实现分支数量界。

建议引用为 zzzzzzzzc1019，*Sharp component counts for integer budgets under endogenous thresholds*，GitHub 研究记录 v0.2.0，2026。引用时附所使用版本的提交永久链接。
