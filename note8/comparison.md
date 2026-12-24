# 札记 8 的查新边界与反向推导

[主页](README.md) · [数学证明](proof.md)

**结论。** 本札记公开的是一项可检验的数学主张及其证据。既有研究已覆盖无偏移求解、时移语义、区间收缩及其最短路径计算。以下对照没有建立全球优先权。需要优先排查的是局部计数式 (1) 能否从已知的区间距离比较定理直接推出。

## 1　哪些部分已经能直接还原

**离线最少换站。** Eppstein、Goodrich、Löffler（2011），[Tracking Moving Objects with Few Handovers，预印本定理 1](https://arxiv.org/pdf/1105.0392)。把每个码允许的极大连续时段当作传感器覆盖段，单覆盖、轨迹完全已知时，最少交接与零偏移问题对应。以当前可用段中最远的右端作为下一步是已知的离线贪心方法。这个步骤不独立主张创新。

**带长度限制的分段。** Buchin、Driemel、van Kreveld、Sacristán（2011），[Segmenting trajectories](https://josis.org/index.php/josis/article/view/19)。Alewijnse 等（2014），[A Framework for Trajectory Segmentation by Stable Criteria](https://doi.org/10.1145/2666310.2666415)。在收缩请求 Y 上，整段交集非空是向子段遗传的判据，段长下限是向超段遗传的判据。端段另设保护长度，单段全程有效时无需保护。通用分段框架已覆盖这类算法思想。这里没有以动态规划本身为贡献。

**区间收缩最短路。** Hoang、Lendl、Wulf（2023），[Assistance and interdiction problems on interval graphs](https://doi.org/10.1016/j.dam.2023.06.046)，[预印本第 3 节和定理 3](https://arxiv.org/pdf/2107.14550)。该文将距离定义为从 s 到 t 的最短相交区间链的区间数，在允许替换最多 k 个区间时研究最大化该距离的计算问题。本文的共同平移可以直接还原到其距离对象。

具体地，对每个符号的极大有效段 $[l,r]$，把拍 i 对应到实线单元 $[i,i+1]$，原区间是 $[l,r+1]$。若 $l>0$ 则左端内移 J，若 $r<n-1$ 则右端内移 J。删除收缩后不覆盖完整单元的区间。结果正好表示该符号在 Y 中的有效段。对 $n\ge2J+1$，共同平移下的最少段数等于收缩后从 0 到 n 的最小覆盖区间数。任意覆盖可按右端递增形成一张整数分段表。把名义第 J 拍的码向左延伸到首拍，倒数第 $J+1$ 拍的码向右延伸到末拍，因端部的 Y 包含相应内侧 Y，延伸合法且不增加更新。这也构造了端段保护。更短时域直接检查公共码。全体收缩等价于该文的预算取全部区间，因为缩短区间不会缩短最短链。独立偏移仍有内部最短段长的附加限制。

**反向检查。** 上述定理 3 解决最短链受干预后的计算复杂度，不能仅从其算法复杂度结论读出式 (1)。而且一般的任意区间收缩没有这里的固定半径约束。例如在 $[0,2m]$ 上给出 m 份左半区间与 m 份右半区间，每份各收缩为其半区内一个不同的单位单元。原最短链长 2，缩后长 $2m$。该例只说明还需要额外假设，不能排除其证明技巧或其他结果已覆盖固定半径情形。

## 2　容易混淆的量词

- Bubeck、Rabani（2019 预印本），[Parametrized Metrical Task Systems，引理 12](https://arxiv.org/pdf/1904.03874) 的均匀度量集合请求对应换码费用。在线策略与离线最优之比和本文两种离线最优之比有不同分母。
- Rodionova、Lindemann、Morari、Pappas（2022），[Temporal Robustness of Temporal Logic Specifications](https://arxiv.org/abs/2203.15661) 已研究同步、异步谓词时移。此处移动一张预定表的内部切点且要求所有实现非空。
- Liu 等（2016 卷期），[Robust optimal control of switched autonomous systems](https://doi.org/10.1093/imamci/dnu032) 处理切换时刻扰动的性能鲁棒性。此处固定目标动作，代价为参数变化次数。
- Zhang 等（2026 卷期），[Data-Driven Quantitative Multiobjective FCS-MPC](https://doi.org/10.1109/TPEL.2025.3644891) 研究 NPC 权重对开关频率与中点电位的定量调节。本札记在指定命令词上研究参数写入，未比较该控制器的整体性能。

## 3　什么证据会改变结论

已核对公开题录、摘要和部分可取得的全文，包括最少换站与区间图收缩的上述定理。检索词组包括 minimum handovers / required overlap / trajectory segmentation with minimum duration / interval shrinking shortest path / robust interval covering / switching time jitter / metrical service systems / temporal robustness。尚未穷尽所有语种、付费库、专利、学位论文或前后向引文。上述文献的定理号均按所链预印本。

若存在对带标签的区间链收缩前后直接按原换站位置计数的结果，须检查它是否同时保留两端、相邻参考码排除、切点全称扰动和段长下限。若只需直接代入即可得到式 (1)，就应改称已有结果的应用。若仅有统一常数界，则继续核对局部计数及构造的增量。反例只需在固定字典、鲁棒可行时发现一张参考表使式 (1) 失效。邀提供定理号、参数对照或可复算反例。
