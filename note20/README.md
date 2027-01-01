# 研究札记 20　容差改变闭环命令后，三电平 NPC 还能达到怎样的跟踪性能？

**Closed-loop tolerance margins and controller-independent tracking limits for a three-level NPC rectifier**

zhang, chen · v1.0.0 · 技术研究记录，未同行评审

[电流性能下界与证明](physical.md) · [闭环性能界与反例](tolerance.md) · [最少干预与动作树](TAC_B1_K2/README.md) · [D2 整机对照](paired/README.md) · [快速复核](check.py) · [文件校验](SHA256SUMS)

## 一　要解决什么问题

三电平 NPC 的预测控制器要跟踪正弦电流、平衡中点电压并减少开通。在同一组物理约束下，性能不合格可能来自电路本身、代价函数能表达的动作、容差表的更新时间，也可能来自闭环对微小参数偏差的敏感性。本篇用同一套开通计数和明确的验收窗口把这些问题分开。

| 先问什么 | 本次可以复核的答案 | 证据的适用范围 |
|---|---|---|
| 换用任意控制器有希望吗 | 电感比在 0.70 至 0.75 时，2000 拍预算 1777、差压 8 V 下跟踪 RMSE 严格大于 1.4416 A | [正弦参考的离散电路及物理下界](physical.md)，电感窗内恒定 |
| 一组权重能选到需要的动作吗 | 构造初态下首拍加权法要求相互冲突，容差法可选到所需动作 | [首拍比较和连续参数消元](TAC_B1_K2/README.md) |
| 至少更新几次 | 无外部替换时最少两次，存在通过 10 万拍的表 | 标称构造历史，时域 2000 至 100000 拍，误差上限 1.44 至 3 A |
| 允许多大的向上容差误差 | 在 2000 拍、1.44 A 线下，固定尾部增量允许 40 个连续写入码，逐拍任意增量允许 14 个 | [基准表和在线扰动集合](tolerance.md)，每码为原容差的百万分之一 |
| 相同的开通数能否决定跟踪质量 | 两条轨迹仅交换相邻两拍的命令，开通峰值和差压峰值均相同，RMSE 从 1.439331 变成 1.440136 A | [12 个扰动时刻](TAC_B1_K2/witness.py)，降阶闭环 |
| 有局部稳定实例吗 | 另一标称周期轨道的半周期收缩率小于 0.997，周期总开通为 1684 | [固定相位的局部证明](TAC_B1_K2/orbit.py)，不覆盖任意启动状态 |
| 整机记录能说明什么 | 六次仿真复核了 12006 个窗口，W02 和 E02 总开通同为 3428，最坏窗口相差 10 | [原有 D2 仿真摘要](paired/summary.csv)，未把构造轨迹视作整机验证 |

**最值得先看的反例。** 固定尾部增加 0.40 合格。只把同一增量改为从第 304 拍才加上去，RMSE 达 1.441268 A，超过 1.44 A。实际更新时刻影响状态和未来可用动作，单靠固定容差扫描无法评价在线更新的最坏风险。

**English summary.** Under a specified sampled NPC model we give a multiscale lower bound for current tracking over a full grid period. It rules out a 1.44 A target at low inductance for the stated voltage and turn-on limits, independently of the controller. At nominal inductance we separately analyze a constructed history, a locally contracting periodic solution and six archived full-model runs. For the constructed history, two parameter updates are necessary and sufficient over the stated horizons. The first failure under independently varying upward tolerance errors occurs earlier in amplitude than under a constant tail offset. A two-command permutation changes the tracking verdict without changing either peak turn-ons or peak capacitor imbalance. These statements have different hypotheses. The full-model runs do not validate the entire reduced-model certificate.

## 二　复算顺序

采用 Python 3.12.16、NumPy 2.3.5 复核。不要用优化模式关闭断言。下列命令从本篇目录启动。快速入口按 Git 存储的 LF 换行核对所有列入清单的文件。代码仅作离线研究，不控制硬件。

~~~text
python -B check.py
~~~

快速入口校验归档表，复算有理数下界、420 组小块、两拍分歧、跳变与相切反例、局部收缩和动作树。它不运行全部长搜索。

| 目的 | 命令 | 可对照的输出 |
|---|---|---|
| 重新生成两端无价格最小值 | `python -B physical/recompute.py` | 六个格点极小值和标称短块 |
| 检查最弱偏移与标称带价格项 | `python -B physical/recompute.py --trial` | 394118622114486 和 395782693005122 |
| 重新生成所有偏移的带价格数据 | `python -B physical/recompute.py --all` | 逐项对照 [phases.csv](physical/phases.csv)，每个相位均有断言 |
| 独立 27 状态转移 | `python -B physical/explicit27.py` | 偏移 36 与 20 的精确整数总和 |
| 连续参数排除及 10 万拍正向核对 | `python -B TAC_B1_K2/audit_k2.py --full --interventions` | 无替换的两次更新和一次替换的排除 |
| 逐拍容差盒及独立宽度优先核对 | `python -B TAC_B1_K2/tree.py`、`python -B TAC_B1_K2/bfs.py` | [2000 拍明细](TAC_B1_K2/envelope2000.csv)，28469 叶，1 个失败 |
| 共同尾部与单次改变 | `python -B TAC_B1_K2/constant.py`、`python -B TAC_B1_K2/single_step.py` | 0 至 0.50 有 41 个区间，前 32 个覆盖 0 至 0.40 |
| 4000 拍逐窗检验 | `python -B TAC_B1_K2/long_window.py` | [4000 拍明细](TAC_B1_K2/envelope4000.csv)，半径 0.08 共 10988 叶 |
| 单一路径与零容差基准 | `python -B TAC_B1_K2/long_example.py`、`python -B TAC_B1_K2/zero.py` | 一条 4000 拍样本与开通超限对照 |
| 冻结记录和 D2 整机对照 | [paired 复算说明](paired/README.md) | 455 行重评分、6 组整机摘要、2001 对窗口和首个分歧 |

长搜索耗时随机器而变。日志中的秒数和浮点展示值不参与证明。2000 拍与 4000 拍结果是前期完整枚举归档，本版重新核验了归档一致性、短例与边界见证。完整重跑请分别执行上表命令。

### 数据边界

1. 公开的是推导、构造用历史命令、整数证据和派生结果。第 14 篇内的冻结记录已随仓库提供。整机原始 MAT、SLX 和第三方论文不随本篇分发。
2. [MATLAB 入口](TAC_B1_K2/run_B1_K2.m)附有复现实验配置。整机迁移需自备对应的 NPC_E3_D2 模型与 E3 核心源文件。已有六组整机对照和该入口拟做的迁移试验是独立的两批。
3. 本篇没有证明任意工况的全局稳定性或递归可行性。局部稳定性、有限轨迹的鲁棒半径、冻结档案的分数重排和真实硬件性能各有不同量词。物理下界仍需独立代码和数学复审。

## 三　与前期工作及相关理论的关系

- [第 14 篇](../note14/README.md)涉及加权法能够选择的动作和有限时域差距。[第 16 篇](../note16/README.md)与[第 17 篇](../note17/README.md)涉及权重边界及物理性能限制。[第 19 篇](../note19/README.md)研究共同权重的性能保持。此前的推导、数据和其他线路见[数学索引](../MATH.md)。
- [Geyer 与 Quevedo，2014](https://doi.org/10.1109/TPEL.2014.2306939) 和 [Riar、Geyer 与 Zane，2017](https://tobiasgeyer.org/RiGZ17_MPDxC.pdf) 是有限控制集长时域搜索和变换器预测控制的相关工作。分支搜索、离散动作和动态规划均已有深厚基础。
- [性能差恒等式的讲义](https://wensun.github.io/CS4789_data/PDL.pdf)和 [Frongillo 与 Waggoner，2021](https://arxiv.org/abs/2110.14031)提供性能差与损失传递的数学参照。[Wabersich 与 Zeilinger，2021](https://doi.org/10.1016/j.automatica.2021.109597)提供预测安全过滤的相关背景。这里关注的是具体容差选择器的可达动作、物理性能下界和可复算的边界实例。
- 文献对照仍在进行。本文作为公开研究记录，不主张已取得全球优先权。
