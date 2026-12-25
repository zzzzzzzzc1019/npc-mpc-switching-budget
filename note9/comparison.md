# 查新记录与主张范围

2026-12-25 · [札记 9](README.md) · [证明](proof.md)

## 最接近的是同一项目的前作

[札记 8 第 4、5 节](https://github.com/zzzzzzzzc1019/npc-mpc-switching-budget/blob/6b1889779642bddd6f95bff4dea4d5cd86bbf5a9/note8/proof.md) 已经给出固定字典下二码的倍率 1 和三码的倍率 2，并说明任意非连续请求在重新选码时可能出现无界倍率。本文的七拍例是该已有现象的重述与拼接。此处不把固定二码、单个三码反例或普通分段算法列作新结果。

本稿补充的假设是每一拍的资格集在同一数轴上都是区间。对固定幅值误差，所有二值选择都可以被同一对极端代表值替换，且不会丢失任何原先可用的拍。由此把自由选码还原到固定二码。第 4.1 节将近距离冲突与过长交替子序列写为幅值上界，第 4.2 节给出固定偏移的变化点计数及取等构造。这些推导与具体 NPC 联合区间证书值得公开检验，不能据此断言它们在数学文献中没有先例。

## 外部对照

1. Katz、Nielsen、Segal（2003），[Maintenance of a Piercing Set for Intervals with Applications](https://doi.org/10.1007/s00453-002-1006-1)。区间刺穿和端点选择已有成熟方法。固定分段后最少参数种类可直接归入这一问题。二值极端代表的选择与经典贪心非常接近。
2. Gaspers、Szeider（2011），[Kernels for Global Constraints](https://ijcai.org/proceedings/2011/98)。有序区间域中的不同取值数约束已有算法。Petit、Beldiceanu、Lorca（2011），[A Generalized Arc-Consistency Algorithm for a Class of Counting Constraints](https://ijcai.org/proceedings/2011/114)。Change 等计数约束已有表达框架。因此仅把两个计数并列不足以支持新颖性。
3. Eppstein、Goodrich、Löffler（2011），[Tracking Moving Objects with Few Handovers](https://arxiv.org/abs/1105.0392)。零偏移、给定覆盖段时的离线换站问题可解释最少切换。Alewijnse 等（2014），[A Framework for Trajectory Segmentation by Stable Criteria](https://doi.org/10.1145/2666310.2666415)。分段准则与持续时间下限已有一般算法。
4. Rodionova 等（2022 预印本），[Temporal Robustness of Temporal Logic Specifications](https://arxiv.org/abs/2203.15661)。同步和异步时间鲁棒性已有系统讨论。本稿偏移对象是预定的各次写入，规则要求偏移后各段非空。
5. Yang 等（2024），[A novel satisfactory model predictive control based on current variance for high power three-level-NPC rectifiers](https://doi.org/10.1049/pel2.12794)。利用满意区间进行控制选择与本文固定命令后反求容差表有直接工程联系。本文没有做控制性能优越性比较。

检索覆盖公开学术网页、预印本、会议论文和期刊可访问部分。关键词包括 interval piercing、AtMostNValue、Change constraint、few handovers、stable segmentation、temporal robustness、two-level step approximation 和 NPC satisfactory predictive control。未作全库或专利穷尽检索。最应继续检查的是已有结果能否直接给出自由二值、闭幅值误差、全称切点偏移与更新上限同时存在时的临界公式。欢迎提供等价定理和具体映射。
