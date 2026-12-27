# 札记 14　调权与给容差，何时能达到相同的 NPC 控制目标？

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [项目首页](../README.md) · [前一篇](../note13/README.md) · [相关文献与查新范围](prior.md)

**核心问题。** 保持同一预测器、采样时序、动作域和验收指标，只改参数，能否选中预算内的最优动作？当做不到时，损失有多大？“更好”要先指定比较指标。下文区分单拍预测损失、整窗冻结重评分、有限时域反馈和整机仿真。

**English summary.** Under the original unscreened three-level NPC action selector, the best nonnegative weights can incur up to two or three times the optimal excess prediction cost with one or two turn-ons left. Both constants are sharp in explicit one-latch NPC state families, even with two freely chosen coefficients. Exact attainment depends on the tie rule. Strictly unsupported examples approach the same limits. A separate short-horizon example certifies a current RMSE gap and shows how budget screening removes it. A full-model simulation series tests a predicted intervention at decision 1910. These results do not establish hardware performance or recursive feasibility.

## 从工程问题选择入口

|问题|经验证的答案与范围|
|---|---|
|为什么继续调参可能无效？|[单拍锐界与电路构造](sharp.md)。外部评分固定，剩余开通数为 1、2 时，未预筛加权法的最小超额损失与最优值的倍率上限分别为 2、3。|
|什么几何条件下会达到锐界？|[至多三个竞争动作的证据](dual.md)。给出任意非负双权重与实际编号裁决下的判据，以及取等、近取等的必要条件。|
|什么时候容差能直接算到最优？|[整窗反求](loss.md)。固定输入库和滑窗开通上限，最小化最坏单拍基础分增量。对 58 条整机仿真记录放开两项逐拍权重后，57 条仍有严格差距，1 条追平。|
|容差能否改善真正的电流指标？|[短时反馈证明](scalar.md)。在指定初态和连续电感盒内，固定 E3 可达前三拍全局最优，任意逐拍调权仍有正差距。预算预筛可消除它。|
|三个可调权重能否都换成阈值？|[四目标对照](four.md)。保留电流目标，独立限制压差、开通和共模。前三拍贪心筛选达到最优，四拍失效。|
|实测整机仿真输入能否见到类似限制？|[S23、S01](deadline.md)。S23 在特定码域中需要命中第 1910 拍，C05–C11 检查通过。S01 另有一个不限非负权重仍无法选中的动作，干预后的全程表现未测。|

## 统一记号

$X$ 为预测三相误差平方和，$Y$ 为预测压差平方。原模型 $F=(X+vY)/10^4$，$m$ 为开通次数。W 最小化 $F+\lambda_{\rm sw}m/6$。M2 是为该加权式反求系数的办法。$q=10^6\lambda_{\rm sw}$ 为价格码。E3 在 $F\le\min F+\varepsilon$ 内先最小化 $m$，再按 $F$ 和动作编号。两者保留相邻电平限制与一拍延迟。预测损失以 $g=6\times10^6(F-\min F)$ 表示。涉及不同归一化的章节均单独注明。

## 复核

在完整仓库的 `note14` 下，用 Python 3.10 或更新版运行下列命令，保留断言，无须外部模块。相邻目录提供公开的电路模型、区间运算和前期计数表。各程序通过与否以退出状态和断言为准。

```text
python -B sharp.py
python -B double.py
python -B scalar.py
python -B four.py
python -B loss.py
python -B frozen.py original
python -B spot.py original
python -B variable.py original
python -B last.py
python -B branches.py
```

`original.csv.gz` 保存四类分数差，`original_angles.csv.gz` 只保留可能改变结论的行的合法候选坐标。另有决策分支比较余量、窗口计数和 C05–C11 汇总。原始波形、专有模型、个人文件路径和登录信息均不在复核材料内。程序可核验派生数据之后的计算以及设定模型的物理构造，独立复建原始整机测量仍需相应仿真条件。

这是可复核的研究札记。没有硬件、无穷时域、所有电感、全局首创或已通过同行评审的主张。
