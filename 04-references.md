# 相关工作与问题分界

[首页](README.md) · [数学问题](02-guarantees.md)

有限窗口、切换次数、加权和的局限、ε 约束和分位数都有既有理论。本文记录的是一组具体的 NPC 决策定义、推导、验证问题和可复现反例。下列文献是核对问题边界的入口，不是穷尽性综述。没有把“暂未找到完全一致的表述”解释成“此前不存在”。

## 变换器与多目标决策

1. [Halffmann 等，2022，Exact algorithms for multiobjective linear optimization problems with integer variables](https://doi.org/10.1002/mcda.1780)。综述加权和、支撑解与 ε 约束等经典概念。[手算例子](01-model.md) 只说明三值开通决策中可能出现的非支撑点。
2. [Jun、Nguyen 与 Kwak，2020，Three-Phase Three-Level Neutral Point Clamped Rectifier with Predictive Control Method without Employing Weighting Factor](https://doi.org/10.3390/app10155149)。NPC 整流器的电流、电容电压和参考量采用两拍延迟补偿。这里将其视为时序基础。
3. [Zhenbin Zhang 等，2018，Robust Predictive Control of Three-Level NPC Back-to-Back Converter PMSG Wind Turbine Systems With Revised Predictions](https://doi.org/10.1109/TPEL.2018.2796093)。预测修正涉及参数鲁棒性。单次预测误差与跨窗总开通数之间仍需建立可达性条件。
4. [Hartmann、Karaca、Dorfling 与 Geyer，2025，Switching Frequency Limitation With Finite Control Set Model Predictive Control via Slack Variables](https://doi.org/10.1109/TCST.2025.3527876)（[公开稿](https://arxiv.org/abs/2312.05916)）。用 IIR 估频及松弛变量惩罚超限。本文的主指标是对齐的有限窗口内整数开通计数。
5. [Xu Zhang 等，2026 年正式刊期，Data-Driven Quantitative Multiobjective Finite-Control-Set Model Predictive Control for Three-Phase Three-Level NPC Inverters](https://doi.org/10.1109/TPEL.2025.3644891)。以滑窗平均频率和中点电位指标为输出，使用紧格式动态线性化调节权重。这里关注给定策略在下一窗能否逐窗守住硬上限。

## 切换资源、递归可行性和统计范围

6. [Gao 与 Li，2012，Linear–quadratic switching control with switching cost](https://doi.org/10.1016/j.automatica.2012.03.006)。总切换次数的基数约束与基于动态规划的分析已有先例。NPC 一拍可以发生多次器件开通，计数单位需要明示。
7. [Müller、Angeli 与 Allgöwer，2014，Transient average constraints in economic model predictive control](https://doi.org/10.1016/j.automatica.2014.10.024)。有限时间平均约束给出直接参照。本例的对齐窗口可写为每拍平均不超过 1777/2000。滑动窗与对齐窗要求不同。
8. [Wildhagen、Jones 与 Allgöwer，2020，A Resource-Aware Approach to Self-Triggered Model Predictive Control](https://arxiv.org/abs/1911.10799)。资源限制下的递归可行性和收敛性有明确假设。此处固定策略的验证还要纳入锁存动作、阈值更新和回退。
9. [Li 等，2025，On stability of model predictive control with finite-control-set constraints and disturbances](https://doi.org/10.1016/j.automatica.2024.111982)。有限控制集与时变扰动下的稳定性研究，可用于辨析稳定性和预算可行性的区别。
10. [Oliveira 等，2024，Split Conformal Prediction and Non-Exchangeable Data](https://jmlr.org/papers/v25/23-1553.html)。非交换数据的覆盖结论要求附加条件。每拍三个嵌套门限来自同一候选集，跨拍状态又由闭环关联。不能把 6,000 项视为 6,000 次独立实验。

## 邀请核对的具体问题

欢迎提供包含下列要素的先例，尤其是有定理编号、适用集合和可复现实验的工作。

- 对固定的离散闭环策略，在窗前验证下一窗口内器件开通总数的硬上界。
- 给出未来可达状态下特定有序门限的保证，明确处理可行组变化与空集回退。
- 区分一拍延迟下的命令计数与施加计数，并给出跨窗重复运行条件。

引用上述论文仅说明已有技术背景。本项目的数值、算例和证据等级见[复现实验](03-experiments.md)。
