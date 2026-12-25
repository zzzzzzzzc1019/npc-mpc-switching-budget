# 加权法选不出的动作，能改变 NPC 整窗验收吗？

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [项目首页](../README.md) · [数学索引](../MATH.md) · [上篇 · 权重反求与写回](../note11/README.md)

**在一个明确限定的决策机会下，可以。** 10 kV、1 MW SST 前级三电平 NPC 的降阶反馈模型中，取同一个初态、相同的前缀与后续控制律，只允许第 184 拍改变代价函数参数。即使在该拍搜索整个非负二维权重平面，加权法也无法同时满足 2000 拍窗口最多 1777 次开通、上下电容压差不超过 8 V。仅一次相对容差干预可以做到。

|第 184 拍的选择|最坏窗口开通数|差压峰值约 V|末周期电流 RMSE A|结论|
|---|---:|---:|---:|---|
|原权重，ID 20|1787|7.799379|1.325410|开通超限|
|调权后保持，ID 10|1771|8.060149|1.329577|差压超限|
|容差 0.0019，ID 19|1777|7.799379|1.323336|通过|

前两行穷尽了该拍所有加权法可选动作。第三行的 3970 拍总体电流误差略有上升。改变干预时刻后，原加权法同样可能达标。电感失配 ±30% 的两个端点均未通过。**证据限于指定降阶模型，尚无该干预的 MATLAB 整机或硬件验证。**

## 读者路线

1. **[闭环干预与实际控制步骤](control.md)** 从 18 个候选出发，用一条不等式排除目标命令在全权重域内的可选性。再检查改变后续控制律时，局部效益为何反转。附首次触发规则、简单对照和负结果。
2. **[统一门限、三档容差与证明](theory.md)** 严格胜出的固定加权控制器可用 $\{w/6,w/3,w/2\}$ 三档容差逐拍复现。一条 4000 拍轨迹即使允许每档另选中点权重也至少要三组参数。档数少不代表切换少。
3. **[连续参数域证书](certificates.md)** 两段不同的历史具有相同开通余额。只优化末两拍，在相同 1777 次预算下最优恒参控制律的排序相反。给出整窗误差、最少更新数和独立消元方法。
4. **[文献对照和主张边界](comparison.md)** 开通价格断点与保序回归存在直接数学联系。本文保留严格取等见证、受限干预分离和相反方向的反例，作为待独立复核的研究记录。

[第 283 拍与另外 26 条仿真记录](theory.md)还给出了另一个量。第 283 拍即使取到最有利的连续权重，原加权法的目标动作仍与最小代价相差约 0.0001427775。这个量可以用来检验数值误差会不会改变排除结论。

## 能否用于控制

记 $p=w/6$。当原 W 最优动作恰开通两次且其基础代价也最小，记一次、零次开通的相对基础代价为 $l,h$。首次出现 $2p<l<h<3p$ 且组内唯一时，以 $(l+h)/2$ 为单拍容差，下一拍恢复原权重。该判据只读当拍分数，用于仿真对照。

第 11 篇的 8 个循环权重点中，原 W 通过 3 个，以上规则通过 7 个。追加 20 个进入循环前的权重点中，分别通过 10、13 个。它们共享同一仿真快照，不能当成 28 个独立工况。增加几何检查后的通过数分别为 6、13。当前优先保留简化规则作旁路记录，把几何检查用于离线证明。

[MATLAB 旁路函数和手算示例](shadow.md)可用于读取现有候选表，记录首次触发。示例尚未在 MATLAB 执行，不直接改动开关命令。

## 如何复算

在完整仓库根目录运行 Python 3.10 或更高版本。只用标准库，不开启 `-O`。程序读取本仓库第 6、11 篇的公共文件，不需要 MATLAB 或私有波形。任何断言失败都应停止引用相应结论。

~~~bash
python -B price-transfer/pulse.py
python -B price-transfer/regret.py
python -B price-transfer/verify.py
python -B price-transfer/bank.py
python -B price-transfer/cross.py --long
python -B price-transfer/guard.py
python -B price-transfer/mismatch.py
python -B price-transfer/dispatch.py
python -B price-transfer/dispatch.py --ablate
python -B price-transfer/dispatch.py --entry
python -B price-transfer/dispatch.py --entry --ablate
~~~

|入口|实际核对内容|
|---|---|
|[pulse.py](pulse.py)|第 184、69 拍全权重域、后缀命令、双约束、参数裕量及第二种数值内核|
|[regret.py](regret.py)|27 条已有 F01 候选表的连续权重最小差距与有理数回代|
|[verify.py](verify.py) 与 [seed.json](seed.json)|两段标称前缀及一份仿真快照的两拍最优性|
|[bank.py](bank.py) 与 [cross.py](cross.py)|三档取等、12000 行现有记录、更新数与 864 段冗余验证|
|[guard.py](guard.py)|预算耗尽时对两种修正规则的比较|
|[mismatch.py](mismatch.py)|预测值保持标称时改变对象电感|
|[dispatch.py](dispatch.py)|单次触发规则。`--entry` 选追加点，`--ablate` 逐项去除判断条件|

## English summary

For one prescribed intervention time in a delayed three-level NPC model, no nonnegative weighted-sum parameters yield both admissible sliding-window counts and an admissible capacitor-voltage difference after feedback resumes. One relative-tolerance decision does. Changing the intervention time can remove this separation. A fixed positive switching price with strict inter-group winners also admits exact causal replay using three tolerance levels. A reduced-model trajectory requires three parameter pairs even if the neutral-point weight is free. We report failed inductance-transfer tests and separate replay from performance improvement. This is a reproducible research note, not a deployment certificate.
