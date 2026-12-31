# 研究札记 19　共同权重下，保持性能可以比保持命令多容许多少误差？

**Sharp robustness ratios for shared weights in finite-control-set predictive control**

zhang, chen · v1.0.0 · 公开研究记录

[倍率定理与取等证明](proof.md) · [NPC 边界复算与实验方案](NPC.md) · [独立组合检验](independent4.py) · [完整复算包](FCS_performance_reproducibility.zip) · [校验值](SHA256SUMS)

[第 18 篇](../note18/README.md)逐窗检查单只开关管的开通次数。本篇追问，当控制器内的权重出现写入偏差时，究竟需要保持每一拍的命令，还是只要保证控制效果和器件约束？两者允许的误差有多大差别？

## 两个半径

在预先指定的有限时域内，所有工况共用一个固定权重。工况的初态、控制器同分顺序和外部验收准则预先给定。选定中心后，命令半径要求所有扰动都保持各工况的原命令序列，性能半径允许命令改变，只要求每个工况都满足硬约束和给定损失上限。分别在全部合格实中心上取上确界，记为 $R_C$ 和 $R_P$。中心可以不同，边界也可能不属于可行域。

对 $S$ 个工况、每个工况 $H$ 拍二元决策、一个标量共同权重，设其中恰有 $d$ 个工况各自存在会导致失败的权重，$1\le d\le S$。在[证明页](proof.md)的假设下，有

$$
\max\frac{R_P}{R_C}=1+S(n-1)-d.
$$

这里的最大值是在相应控制系统类别中取的。一般二元系统可取 $n=2^H$，满足规定单调与交换条件的系统可取 $n=1+H(H+1)/2$。两种构造都只需要改变工况初态，控制器与终端测试保持相同。

| 模型类别 | $H=8$ 时的 $n$ | $S=3,\ d=2$ 时的最大倍率 |
|---|---:|---:|
| 一般二元 | 256 | 764 |
| 有序二元 | 37 | 107 |

本次进一步将实际倍率距上界的差额分成三项。它们分别衡量单工况缺少多少可用历史、多少次工况变化同时发生，以及合格区间损失了多少长度。**若倍率的绝对差额小于 1，合格参数集必须连通。** 差额等于 1 时已有反例。详见[差额恒等式及切点偏移界](proof.md)。

## 三电平 NPC 的独立计算

NPC 算例有两个权重、27 个命令，超出上述标量二元定理的范围。这里直接用闭环比较和逐管计数计算两种半径。对指定三工况降阶模型和局部候选域，理想评分下得到

| 比较指标 | 保持命令 | 保持性能 |
|---|---:|---:|
| 708 个整数码中心中，整个单位误差方框均合格的中心数 | 0 | 234 |
| 最佳整数中心的半径，单位为权重码 | 0.464968 | 1.382019 |
| 最佳连续中心的半径，单位为权重码 | 0.804515 | 1.502348 |

整数中心的最佳半径之比约为 2.9723，连续中心约为 1.8674。两个高电感边界试验中，同一窗口的总开通数保持不变，但一只管的计数由 151 增至 152。量化步长的储存精度甚至可以改变这一结果。[计算条件和逐项对照](NPC.md)给出两对原始试验及增大余量后的对照。

## 复核方式

单独下载 [independent4.py](independent4.py)，用 Python 3.12 运行即可核查多工况构造和有限区间分区。仅使用标准库，保留断言。

~~~text
python independent4.py
~~~

完整检查请下载并解压 [FCS_performance_reproducibility.zip](FCS_performance_reproducibility.zip)，在解压目录运行以下命令。第一条核对文件，第二条复核本次增补，第三条覆盖整套离线程序。

~~~text
python run.py manifest
python run.py review
python run.py all
~~~

本版本已在 Python 3.12.16 下通过整套离线检查。包中沿用研究工作稿编号，定理 1 对应严格增益的复杂度，引理 2 对应局部斜率修正，定理 4 和推论 3 对应多工况倍率及差额。有限计算有助于发现反例，不能替代一般证明。第 18 篇的 Lean 结论不自动延伸到本篇。

## Scope and status

The scalar binary result compares separately optimized radii. A deficit below one forces connectedness and controls the displacement of each internal boundary. The two-weight rectifier calculations use a separate finite-horizon certificate. The paired tests concern the reduced model. The full D2 experiment is pending. The MATLAB driver requires a local plant model and the offline Python checks do not.

本札记与程序使用了 AI 辅助推导、编程与文字整理。结论仍需同行复核。这里不主张优先权、期刊发表、连续电感域保证、长期稳定性或硬件验证。引用请注明版本及 Git 提交。

[返回研究首页](../README.md) · [数学工作总索引](../MATH.md)
