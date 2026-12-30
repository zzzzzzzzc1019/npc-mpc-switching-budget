# 研究札记 18　逐器件限频下的 NPC 双权重选择

**Lean 4 verification of device switching limits and conditional optimality for three-level NPC control**

zhang, chen · v1.0.0 · Lean 4.19.0

[下载完整证明与复算包](LeanPaper2.zip) · [SHA-256](SHA256SUMS) · [中文证明说明](LeanPaper2/README.md) · [主定理](LeanPaper2/Npc/Controller.lean) · [内核检查记录](LeanPaper2/evidence/Lean-kernel.txt) · [程序复算记录](LeanPaper2/evidence/verification.txt)

[第 17 篇](../note17/README.md)发现，12 只器件的平均开通频率满足设计要求时，最忙的器件仍可能超限。本篇在指定降阶模型中追问两个问题。逐管限频会留下哪些命令历史？证明这些历史达到全域最优还需要哪些证据？

## 已经直接验证的结论

设每只器件在任一 2000 拍滑动窗内最多开通 $h$ 次。取 $h=148$ 时，总开通数至多为 $12\times148=1776$，满足项目总预算 1777。反向推断不成立。[拓扑反例](LeanPaper2/Npc/Hardware.lean)给出两条满足相邻换级限制的序列，开通总数同为 1776，单管峰值分别为 148 和 149。反例只涉及合法换级和开通计数。

对三工况联合命令档案，Lean 内核复核了以下有限结论。

| 证据 | 结论 |
|---|---|
| [高电感超限时刻](LeanPaper2/Npc/High.lean)与[存档筛选](LeanPaper2/Npc/Terminal.lean) | 773 条记录中，767 条在同一窗口内至少有一只器件开通 150 次，限额不超过 149 次时可直接排除 |
| [幸存历史的逐窗上下界](LeanPaper2/Npc/Result.lean) | 6 条联合历史中，单管峰值为 147 次的有 2 条、148 次的有 4 条 |
| [六位量化行表](LeanPaper2/Npc/GridData.lean) | 对给定行表，限额 148 次时有 3924 对码点。两个码各允许固定偏移一个末位时，2247 对仍落入联合集合，1326 对保持同一条历史 |

六条联合历史共享完全相同的低电感命令序列。只要能证明另外两种工况的误差均严格低于低电感工况，六条历史的最坏电流误差就必然相等。这个结论不依赖小数舍入。

## 连续权重全域最优性仍有前提

研究对象为一拍锁存的降阶模型，电感比例固定为 0.7、1、1.3。每工况 4000 拍，检查 2001 个相互重叠的窗口，压差峰值上限为 8 V。令 $R_h^\star$ 为满足约束时三个工况中最坏电流跟踪均方根误差的最小值。

给定 [Audit 的八项证明义务](LeanPaper2/Npc/Global.lean)，[命题 5 及相邻限额定理](LeanPaper2/Npc/Result.lean)在形式模型下推出

$$
2.159365559697741\ \mathrm{A}\le R_{148}^\star\le 2.159365559697742\ \mathrm{A},
\qquad R_{147}^\star=R_{148}^\star=R_{149}^\star.
$$

**全域搜索的无遗漏性仍待验证。** 检查末端记录不能发现前序分支是否遭到误删。需要补齐短块能量下界、根域覆盖、分裂与剪枝正确性、末端存档完整性、代表点复现及电气量包络的证明。通常实数与形式权重表示之间的对应也需补证。本文没有据此声称在连续电感区间、整机或实验装置上已获得全局最优权重。

## 如何复查

1. 直接浏览仓库源码时，进入本目录下的 `LeanPaper2`，以 Lean 4.19.0 执行下列命令，检查内核证明和 41 项声明依赖。

```text
lake build
lake env lean scripts/Inspect.lean
```

2. 复算全部数据时，请下载上方压缩包并解压到独立目录。三个二进制命令文件只在包内提供。进入解压后的 `LeanPaper2` 目录，在 PowerShell 中运行以下命令。

```powershell
.\Verify.ps1 -Mode all
```

独立编写的 [Lean 闭环复算程序](LeanPaper2/scripts/ReplayPhysical.lean)从参考表重新生成六组代表权重在三个工况下的 72,000 条决策，逐条与存档相符。加入三个相邻限额见证后，合计 108,000 拍，共执行 1,284,914 次严格比较。这部分属于程序交叉复核。内核证明的确切范围请以 [主定理及其显式前提](LeanPaper2/evidence/Lean-kernel.txt) 为准。

[返回研究首页](../README.md) · [数学工作索引](../MATH.md)
