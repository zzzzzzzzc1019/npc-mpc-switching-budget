# 札记 9 · 复现同一 NPC 命令序列，两个容差值能承受多少写入偏移？

**Two-level tolerance schedules for fixed NPC command replay under amplitude and timing errors**

zzzzzzzzc1019 · 2026-12-25 · v1.0.0 · [证明与计算证据](proof.md) · [前作及文献分界](comparison.md)

**Scope.** A scalar tolerance may be selected anew from a continuum, with at most two distinct nominal values in a schedule. Each sample has a half-open eligibility interval. We give a forced-label criterion for the joint effect of bounded amplitude error, integer update jitter and an update cap. In a 3,970-sample NPC instance, five updates suffice with two values through 43 samples of jitter, or three values through 118. Beyond 118 even unrestricted values cannot reproduce that particular command word. This is an offline, fixed-input result. The four reported closed-loop simulations have no injected timing error. No hardware, causal-controller, or priority claim is made.

## 可以复核什么

在 10 μs 采样、固定中点项权重 0.4、实际电感比为 1.3 的整机仿真记录中，接管后的写入次数从 9 次减为 5 次，采样动作与电气输出不变。最少 5 次的结论仅针对给定目标命令。超出复现边界仍有可能找到另一条满足开关预算和中点电压要求的轨迹。

本札记的理论问题是，**如果两次求解都能自由选取两个容差值，时间鲁棒性是否会使最少更新次数上升？** 对有序区间请求，答案是只要可行，最少次数不升。给定闭幅值误差时，可行性由相反强制标记间的距离决定。一般非连续请求没有这个性质。[札记 8](https://github.com/zzzzzzzzc1019/npc-mpc-switching-budget/blob/6b1889779642bddd6f95bff4dea4d5cd86bbf5a9/note8/proof.md) 已讨论固定字典及非连续反例。

## 运行

在解压后的 note9 目录使用 Python 3.10 以上，保留断言。程序仅用标准库，在当前目录建立临时副本。快速版跳过较耗时的穷举。

~~~text
python -B verify.py --quick
python -B verify.py
~~~

- scores.csv 是公开复核起点。k 是零基拍号，action 为目标动作编号，m 为开通次数，Llo 至 Uhi 是两端点包络，gap_lo 为同组领先下界，后五列数值量纲见证明第 2 节。无同组竞争者时 gap_lo 用大数占位。mask 的第 i 位对应 frontier.py 中 Q 从低到高的第 i 个码。
- pairs.csv 是四次仿真汇总，非数学复核脚本生成的原始测量。changedChannels 表示相对基准发生变化的字段。没有附私有工程、MAT 或 Simscape 模型，无法仅凭此包重跑整机或独立重建评分区间。
- frontier.py 检查上下界见证及整数替代表。timing.csv 中的单切点区间只反映相邻码支持，联合偏移还要满足时序守卫。witnesses.csv 给出连续中心构造。
- binary.py、dual.py、sweep.py 和 critical.csv 对应二值定理、小例穷举、临界数和半径扫描。search.py 通过另一种有限化方法调用 grid.py 核对 cross.csv 的 896 项比较。测试通过只表明结果可复算。
- [较早的相关数据集](https://doi.org/10.5281/zenodo.25548563) 研究跨窗开关预算。本稿是独立补充，作者与旧记录一致。

本目录的文字、派生数据和复核脚本按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 公开。署名 zzzzzzzzc1019。该声明仅覆盖本目录。
