# 研究札记 5 · NPC 开通预算的临界事件与数字容差

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [项目首页](../README.md) · [前版物理证书](../12-physical.md)

**只增加一拍，原来可用的容差段会怎样变化？** 前版给出 11 拍的两支证书。这次从一条可重复出现的短窗缺口出发，区分门限相交、预算耗尽和同开通数动作的评分次序交换，并在 2,000 拍的指定首窗中计算能保持整条动作历史的数字容差。

## 四个可核对的结果

1. [短窗的三个临界点](physical.md)。电感比在 1.24494 至 1.24523 内，按工频预算比例取整，20 至 46 拍共享两个临界点。47、48 拍都只有一段可行容差。49 拍的分裂移到另一处，阈值 0.00152 对应的开通次数从 42 变为 44，跨过预算 43。两个竞争动作各开通一次。文中还给出首次超支历史的归组计数及其适用条件。
2. [电感轴上的分支增量](increment.md)。新增与消失的临界坐标总数受分支数增量函数的总变差控制。单个场景中只有三个预算余量层可能改变通过标签，仍须检查变化沿电感轴重复多少次。
3. [抽象反例与精确系数](abstract.md)。在前缀决定仿射门限的一类抽象系统中，固定的自主规则可使相邻两个时域均无临界点，而中间时域出现指数级数量的临界点。这个构造没有实现 NPC 电路方程。它限制了可以仅靠非扩张性得出的结论。
4. [2,000 拍数字容差](control.md)。在指定初态和 61 个极窄电感盒内，以 24 位二进制小数表示的容差 50331 / 2²⁴ 通过了动作保持检验。决策开通为 1,491 至 1,589 次，预算为 1,777 次。盒的总长度仅占电感比 0.7 至 1.3 的 **0.0000884%**。申请全域证书时程序拒绝返回参数。实际硬件误差、长期稳定性和重复窗口仍待验证。

### English summary

This note tracks changes in the number of feasible tolerance components as the horizon grows. In a narrow inductance band of a reduced NPC model, a pair of events persists for horizons 20–46 and disappears at 47–48. A different event at 49 comes from two actions with equal immediate switching cost. A separate abstract construction attains exponential event counts at isolated horizons. The 2,000-step tolerance certificate covers only 61 small parameter boxes. A uniform certificate over the full inductance range remains open.

## 复算

完整克隆仓库后进入本目录。Python 3.10 以上，只有 screen.py 需要 NumPy。不要关闭断言。脚本会重新生成同名 CSV。上层目录的 npc2、npc3 和 npc4 模块提供上一版的区间运算与物理模型。

~~~text
python -B transition.py
python -B replay.py
python -B continuation.py
python -B tie49.py
python -B checks.py
python -B groups.py
python -B events.py
python -B pathbox.py
python -B deploy.py
python -B cover.py
python -B screen.py
~~~

短窗计算先读 [extra.csv](extra.csv) 中的电感分盒。程序检查全域相接并重算外侧、局部和根条件，布尔列只用于分配检验任务。可对照[事件延续](continuation.txt)、[同成本并列](tie49.txt)、[首次失败计数](groups.txt)和[抽象系数](events.csv)。日志中较大系数用十进制位数缩写，CSV 存完整整数。短窗和长窗分别使用相应的正弦外包实现。

[控制参数说明](control.md) 列出了长窗数据表 [pathbox.csv](pathbox.csv) 的字段含义。可核对[选码结果](deploy.txt)、[全域未决记录](cover.csv)和[浮点场景](screen.csv)。MATLAB 在本目录运行 `result = npc_first_window();`，输出可与 [61 个中心的记录](matlab_replay.csv) 比较。该函数不修改 Simulink 模型，不输出硬件门极指令。离散点复现不代替连续域证明。

## 与相关工作的关系

- [Kruglikov 与 Rypdal 的分段仿射收缩构造](https://arxiv.org/abs/math/0504187)及[熵与多重度](https://arxiv.org/abs/math/0505019)说明单个更新分支的收缩性不足以描述全部动力学。本文计量外部参数轴上的变化位置。
- [Basu 与 Vorobjov](https://arxiv.org/abs/math/0605517)研究纤维同伦类型数。[Lenz 等](https://arxiv.org/abs/2111.06105)处理成本约束词的组合计数。这里要区分同一类型反复出现的次数和不同类型的数量，并检查单个固定规则能否同时实现大量事件的产生和消失。
- [André 的逆向参数综合](https://arxiv.org/abs/1011.0223)已有保持行为的参数反求方法。[Hartmann 等](https://arxiv.org/abs/2312.05916)研究 FCS-MPC 限频，[Zhang 等](https://doi.org/10.1109/TPEL.2025.3644891)用数据驱动方法调节 NPC 多目标权重。本文从具体候选的评分界反推保持动作历史的容差，并对超出已证电感范围的输入拒绝选码。

这是可修订的公开研究记录。欢迎提供直接先例、反例和独立区间复核。本文没有确认学术优先性，也没有把理想模型的开通次数换算为器件损耗或安全结论。
