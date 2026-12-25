# M2 的已有研究与可主张范围

[札记 11](README.md) · [项目早期决策边界](../01-model.md) · [早期闭环反例](../02-guarantees.md)

本次按公开可读原文、机构摘要和项目旧稿逐项对照。检索词包括 “FCS-MPC weighting factor switching frequency analytical selection”, “NPC switching frequency sliding window weighting factor”, “switching penalty limit cycle tuning”, “parametric lower envelope cardinality penalty CROPS”, “inverse method preserving traces”, “三电平 NPC 开关频率 权重系数 解析计算 滑动窗口”。覆盖有限，不是全球查新意见或专利检索报告。未查到同一实验链不能证明无人做过。

|已有工作|已覆盖的部分|本札记具体核对的差别|
|---|---|---|
|[陈卓易等，2022，《一种开关频率可控的有限集模型预测控制》](https://dgjsxb.ces-transaction.com/fileup/HTML/2022-16-4134.htm)，DOI 10.19595/j.cnki.1000-6753.tces.211387|按给定频率与测得频率的误差调整开关代价权重，在永磁同步电机驱动上实验。|开关权重闭环调节已有工作，本例研究从冻结窗口精确反求及同快照重试的收敛失效。|
|[Geyer，2018，Algebraic tuning guidelines for model predictive torque and flux control](https://www.tobiasgeyer.org/Geye18_Weights.pdf)，作者稿|转矩磁链控制中用代数方法定权，并处理与开关努力相关的权重。|本例固定中点权重，以三相桥臂上升沿为整数计量，求全部重叠窗口的共同最小码。不能将解析定权概念本身列为首创。|
|[Novak、Dragicevic、Blaabjerg，2019，APEC](https://doi.org/10.1109/APEC.2019.8722062)，[机构记录](https://vbn.aau.dk/en/publications/weighting-factor-design-based-on-artificial-neural-network-for-fi/)|三电平 NPC 多目标权重的神经网络设计。|M2 在已知有限候选表上计算门限，不训练代理。|
|[Yang 等，2022，ECCE](https://doi.org/10.1109/ECCE50734.2022.9947819)，[机构摘要](https://pure.kaist.ac.kr/en/publications/a-weighting-factor-design-approach-for-fcs-mpc-techniques-based-o/)|三电平 NPC 以 PSO 生成非支配权重，并用聚类选择代表点。|M2 对冻结窗口的计数要求作精确反求，不提供多目标闭环最优性。|
|[Hartmann、Karaca、Dorfling、Geyer，2025，TCST](https://doi.org/10.1109/TCST.2025.3527876)，[作者稿](https://arxiv.org/abs/2312.05916)|在 FCS-MPC 内以 IIR 频率估计、约束和松弛变量限制开关频率。|本例在原控制律外对有限矩形窗口求逆，检查重新闭环后的超限。|
|[Xu Zhang 等，2026，TPEL 41(6)，9667–9679](https://doi.org/10.1109/TPEL.2025.3644891)，[IEEE](https://ieeexplore.ieee.org/document/11301625/)，核至式 (9) 至 (11) 及 CFDL 部分|三电平 NPC 以双权重为输入，反馈滑窗开关频率与中点偏差。开关频率窗为 20 ms。代价中有功率误差及开关次数平方。|此处用电流误差和线性开通数，固定一个权重。核心问题是同初态重试的反求映射有无周期。未复现其控制器，不将本反例归给该文。|
|[Ahuja 与 Orlin，2001，Inverse Optimization](https://doi.org/10.1287/opre.49.5.771.10607)|由指定解的最优性倒推目标参数。|比较逐行动作保持区间与整窗预算的最小可行码，得到两者相容的整数预算集合。|
|[Haynes、Eckley、Fearnhead，2017，CROPS](https://doi.org/10.1080/10618600.2015.1116445)，定理 3.1|随线性惩罚变化，利用最优分段数和代价交点寻找不同分段。|参数下包络、计数单调和交点都有通用背景。本文加入每拍裁决、窗口秩及改变数据的反馈重试。|
|[André、Chatain、Fribourg、Encrenaz，2008，An Inverse Method for Parametric Timed Automata](https://www.lsv.fr/Publis/PAPERS/PDF/ACEF-rp08.pdf)|寻找保留参考行为的参数约束。|本例由单一开关价格得到整条命令的区间，并说明何时纯预算最小码离开该区间。|
|[Perdomo 等，2020，Performative Prediction，ICML](https://proceedings.mlr.press/v119/perdomo20a.html)|决策改变数据，重复最小化可能不收敛。|这里用确定性 NPC 电路递推、离散事件和硬预算给出可按格距区间核验的参数周期。两类问题的目标和假设不同。|

## 贡献判断

1. **基础推论。** 四组直线、每行三道门限、次序统计量、单调性、动作保持区间均有直接数学来源。本仓库早期已写过 ε 的秩反求和加权选择的单调性。此处专门补全原加权法严格同分顺序与所有重叠窗。
2. **可继续审查的技术结果。** 参考命令的左端点、窗口余量与预算最小码相容性的等价式。推导简短，适合作为应用论文中的工具引理。
3. **最值得保留的实例证据。** 同一公开 NPC 快照上，逐轮冻结最小码经相邻码验证后，重新闭环仍出现对一段正格距都成立的二、三周期。两个三周期在压差合格时仍含开通失败点。两种算术实现复算相同轨迹。完整整机尚未验证这一循环。
4. **实际干预记录。** 在相同前缀、相同当拍开通次数下改变一条命令，比较所有滑窗和局部电流误差。独立作为对照，不能与降阶周期串成一条整机证明。
5. **连续域的双向误判。** 由两组参数的共同前缀和唯一活跃比较，严格定位 722 拍分界。两条冻结轨迹在同一区间给出相反的常值合格判断，真实闭环两侧分别发生误接收与误拒绝。证明用到的半空间取交和参数行为保持是已知思想。值得核对的对象是[具体 NPC 反例](boundary.md)及配套的连续域证书。

仅把以上内容作为项目公开研究记录。相同模型、量词、计数、裁决、恒参重试和格距鲁棒证书的直接先例仍待更全面查新。
