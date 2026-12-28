# 研究札记 16　从启动差压和末窗误差排除三电平 NPC 双权重区域

**Local Weight Boundaries and Short-Block Exclusion for Three-Level NPC Predictive Control**

zhang, chen · 2026-12-28 · v1.0.0 · [CC BY 4.0](LICENSE.md)

[English report](Note16.pdf) · [中文推导](repro/m2_joint_r3/proof.md) · [数值复核](repro/m2_joint_r3/复算说明.md) · [相关工作与贡献边界](repro/m2_joint_r3/lit/related.md) · [校验清单](SHA256SUMS)

## Abstract

Which combinations of neutral-point and switching penalties can be ruled out before a long simulation? We study a deterministic, cold-start, three-phase, three-level neutral-point-clamped rectifier with a one-sample command delay. The outer objective minimizes worst-case three-phase tracking RMSE over three fixed inductance ratios. A prefix calculation identifies an open lower boundary for the neutral-point weight. An intersection of scenario-specific decision regions creates a jump in that boundary. A separate calculation relaxes the initial state of each scoring block while retaining within-block voltage coupling and necessary conditions for each selected action to win. The resulting squared-error bounds eliminate 33 closed weight rectangles from contention. These are finite-model results. A separate full-model simulation pair reproduces a predicted first command difference. Only derived summaries are included for that experiment.

## 1　什么可以提前排除

在固定权重下，考察 4000 次决策。每个 2000 拍完整滑窗的开通次数不超过 1777，上下电容差压峰值不超过 8 V。电感比例为 0.7、1、1.3，每个工况内保持恒定。以 $v=\lambda_v$ 记中点权重，$w=\lambda_{sw}$ 记开关权重。

|问题|数值结果|证据限度|
|---|---|---|
|固定 $w$ 时从哪个中点码开始搜索|当 $10^6w$ 为 7865 至 9473 的整数时，精确首码来自同一条严格下边界|只判定前 35 至 180 次决策的差压条件|
|中点下界会连续随 $w$ 增长吗|96 次决策下，开关码从 6858 增至 6859，最小中点码由 389391 降至 309483|两个工况的比较交叉，低分支在交点处为空|
|能否不运行待排除区域的启动轨迹|对 $0\le v\le100$、$0.09\le w\le0.15$，若差压合格，则 0.7 工况 RMSE 严格大于 $\sqrt{32768/6000}$ A|使用已知未来参考、块间放宽、半周期复用。合格比较点的最坏上界为 2.328749103 A|
|全部并列最优解保留在哪里|沿用同一冷启动基准外框并补充名义长前缀，得到 $0.000296<v<80$、$0\le w<0.09$|外包仍含大量不合格或次优参数。中点上端 80 依赖长前缀，不能由 16 状态短块单独推出|

[首码表](repro/m2_joint_r3/first_code.csv)给出的 $v=0.563853,w=0.008531$ 通过前 180 次决策，但在状态 326 违反差压上限。该反例说明起搜码不可直接充当控制器推荐值。

## 2　为什么保留块内判决

末窗的 2000 个计分状态被分为 125 个不重叠短块。各块允许不同的初始三相电流、初始差压与首动作。块内每一步必须满足相邻跳变、差压范围和 MPC 分数比较的必要条件。全部比较对同一个块首差压施加约束。详见[短块证明及数值外包](repro/m2_joint_r3/high/blocks.md)。

在 $[90,100]\times[0.135,0.15]$ 上，以每块 320 A² 为测试门槛。删除赢家比较后这个门槛没有排除任何块。恢复比较后，112 个块的平方和严格超过门槛。该小矩形上长前缀直接计算更快。数据支持排除能力，尚未证明普遍加速。

## 3　整机配对验证

相同开关权重 0.008531，D2 整机仿真，电感比 0.7。F03 和 G 系列的起始条件与降阶证明不同。

|组别|中点权重|最大开通数|峰值差压 V|RMSE A|首次命令差异 / 门极差异|
|---|---:|---:|---:|---:|---|
|F03|1.777360|1677|5.594640|2.320423|基准|
|G01|1.776884|1677|5.594640|2.320423|全程相同|
|G02|1.777933|1697|5.787931|2.300585|1481 / 1482|

G02 的首次变化为 17 → 7，两个动作的开通数均为 1。在共同观测下，开关惩罚项相消。跟踪误差下降同时伴随开通数和差压上升。[冻结回放预期](repro/m2_joint_r2/G_pair_v1/frozen.csv)与[整机摘要](repro/m2_joint_r3/pair_check.json)分开提供。相邻中点码 1777722、1777723 仅有回放预测。

## 4　复算与局限

解压后进入 repro/m2_joint_r3，使用 Python 3.11 或以上版本并保持断言开启。完整短块枚举还需要支持 .NET Int128 的 PowerShell 7.4 或以上版本。请在工作副本中运行。

~~~powershell
python -B screen.py 563852 8531
python -B high/audit_short.py --mirror tails/input.txt
python -B crosscheck.py
~~~

脚本不运行 MATLAB。完整命令见[复算说明](repro/m2_joint_r3/复算说明.md)。公开材料支持规定数学模型的复算。整机部分仅包含参数、预期与派生统计，不含原始 MAT、Simscape 模型或硬件测量。研究没有证明连续电感域、其他初态或未来负载下的鲁棒最优性和稳定性。

前作 [M2 研究报告](https://doi.org/10.5281/zenodo.25684651) 和 [研究札记 15](https://github.com/zzzzzzzzc1019/npc-mpc-switching-budget/tree/7fa4c897ba2b243af6ad54ce456fbdf7e65ea27d/note15) 给出了预算反求、权重范围及离散写入基础。这里的冷启动目标和工况集独立定义。一般的分段仿射性质、时间分解和下界剪枝均有先例。研究以可复算的条件结论与反例公开，不作全球首创声明。
