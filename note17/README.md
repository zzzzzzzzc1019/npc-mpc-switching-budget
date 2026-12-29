# 研究札记 17　性能要求改变多少，三电平 NPC 预测控制才需要重选权重？

**When must the weights of a three-level NPC predictive controller be retuned?**

zhang, chen · 2026-12-29 · v1.0.0 · M2 离线双权重设计

[七页报告](kit/M2-design-limits.pdf) · [计算与实验结果](kit/研究结论.md) · [公式与证明](kit/公式与证明.md) · [复核说明](kit/复核说明.md) · [下载独立复核包](M2-design-kit.zip) · [校验清单](SHA256SUMS)

在 10 kV 固态变压器前级，给定一对中点权重和开关权重，**把每个 20 ms 窗口的开通预算从 1777 次降为 1776 次，会改变最优选择吗？** 在 51 对整机仿真候选中，压差上限为 8 V 时，获选权重不变。上限为 7 V 时，最优者改变，最小的最坏电流跟踪误差上升约 2.63%。两项要求需要联合判断。

[前一篇札记](../note16/README.md)从物理约束排除权重区域。本篇从另一端提问。先固定工况、控制器与计分方式，再求使一对权重保持最优的**验收要求范围**。

## 1　一个可以复用的判据

记 $v=\lambda_v$、$w=\lambda_{sw}$。控制器保留一拍命令延迟和原有同分规则，每个场景使用同一对恒定权重。每次仿真考察 4000 次决策。每 10 μs 移动一拍，对全部 2001 个完整窗口计数。对每对权重 $i$，分别跨工况取最大滑窗开通数 $M_i$、最大电容压差 $D_i$ 和末周期最大三相电流跟踪 RMSE $R_i$。

在固定、已知性能的有限候选集中，给定开通预算 $B$、压差限值 $D$ 和可选的误差门槛 $r$。定义

$$
T_i(B)=\min_{j:\ M_j\le B,\ R_j<R_i}D_j,\qquad\min\varnothing=+\infty .
$$

第 $i$ 对权重是最优者之一，当且仅当

$$
M_i\le B,\qquad D_i\le D<T_i(B),\qquad R_i\le r .
$$

原因是所有误差更低且符合预算者都必须违反压差要求。求唯一最优时，其他同误差候选也必须排除。存在未算完的工况时，要用硬违规或严格的性能下界排除相应竞争者。单独放宽验收条件后，原先的排除证据可能失效。

## 2　降阶模型中的唯一最优区间

固定 13 个中点权重、所有非负百万分之一开关权重码和 6001 个等距电感比，范围从 0.7 到 1.3。电路的电感在每次运行中固定，预测器始终使用标称电感。仅施加开通和压差限制时，$(v,w)=(0.999765,0.007326)$ 唯一最优的条件为

$$
1774\le B\le1779,\qquad D_0\le D<D_1.
$$

$D_0$ 为该候选的峰值压差，约 7.79845740835 V。$D_1$ 为 $(0.888680,0.007102)$ 的峰值压差，约 8.02663831372 V。按毫伏输入，可保持原解的范围是 **7.799 至 8.026 V**。若另设电流误差上限，它还须容纳原解约 2.28527206223 A 的最坏值。接近端点时使用[第 7 节的上下包围](kit/公式与证明.md)，避免用四舍五入值判定等号。

[五条决定边界的记录](kit/profile.csv)及[逐段排除复核](kit/audit_local.py)说明充分性和必要性。另对连续权重区域做了[两工况排除](kit/复核说明.md)。在原要求和指定比较上界下，中点权重的必要上界收紧到 $v<6$。完整外包还依赖此前的计算证据，公开包只含本轮的部分重算程序和早期覆盖索引。**未求出连续双权重全局最优点，也未证明连续电感全覆盖。**

## 3　D2 整机仿真复核

所用电感比为 0.7、1 和 1.3。下表按最坏电流 RMSE 排名，未另加电流限值。结果只适用于这 51 对候选。降阶比较和整机比较采用不同候选集。

| 开通预算 | 压差上限 | 合格对数 | 中点权重 | 开关权重 | 最坏 RMSE |
|---:|---:|---:|---:|---:|---:|
| 1777 | 8 V | 19 | 0.888680 | 0.007166 | 2.212151 A |
| 1776 | 8 V | 18 | 0.888680 | 0.007166 | 2.212151 A |
| 1700 | 8 V | 8 | 0.888680 | 0.007678 | 2.244334 A |
| 1777 | 7.5 V | 14 | 1.110850 | 0.007678 | 2.236512 A |
| 1777 | 7 V | 9 | 1.333020 | 0.007678 | 2.241657 A |
| 1776 | 7 V | 8 | 1.777933 | 0.008531 | 2.300585 A |

- **记录口径。** 138 份整机记录中，104 份用于两张候选表合并后的排名，15 份 H7 诊断记录另列，19 份用于命令边界对照。H8 的 100 项计划中实跑 51 项，另 49 项在同一权重已违反硬约束后跳过。跳过项没有新波形。另有 13 对早期权重，只用于补充敏感性分析。
- **迁移反例。** 在两个模型共有的 42 对权重中，各有 15 对通过，只有 13 对重合。$(1.333020,0.007678)$ 在降阶计算中需要 1790 次开通，在整机仿真中恰为 1777 次。若直接按降阶结果删除它，就会漏掉表中 7 V、1777 次下的最优者。[逐对对照](kit/evidence/h8_transfer.csv)
- **工程口径。** 总开通数不能直接约束最忙器件。电容压差也不能直接约束每只电容相对固定 9 kV 的偏差。初始权重缩放仍需指定无量纲比例。完整的闭环验证保留各项实际限值。
- **下一项待测。** 电感比 0.7187 时，两组代表参数在降阶模型分别得到约 8.1633 V、7.1882 V。该点由历史失效选出，尚待同初态 D2 整机配对。未作盲测、硬件、长期稳定性或学术首创声明。

## 4　复算入口

进入本目录下的 **kit**，或下载上面的独立复核包并进入解压根目录。下列命令使用 Python 3.9 或更新版本的标准库。请保留断言。

~~~bash
python -B check_d2.py
python -B audit_local.py
python -B query.py 1777 7 2.25 --mode full51
python -B query.py 1776 7 2.25 --mode full51
python -B fresh.py 1777 8 --v 0.888680 --w 0.007166 --ell 0.7187
~~~

第一条核对公开的分工况摘要、整机排名和迁移差异。第二条核对降阶证据表的覆盖与不等式。第三、四条以额外的 2.25 A 门槛演示合格数由 1 降至 0。第五条从电路与参考信号重新计算一个降阶工况。原始 MAT 波形、Simulink 模型、全部历史搜索树及若干项目内脚本未随包公开。读者可核查已公开的数值证据，无法仅凭本包重跑原整机仿真。

~~~matlab
s = M2_seed(struct('avg_Hz',7400,'half_V',4,'device_Hz',7400));
[theta,ok,need] = M2_quick(1777,7,2.25)
a = M2_limits(1777,8,2.25,'full51',struct('single_kHz',7.40));
disp(a.competitors)
~~~

[M2_seed](kit/M2_seed.m) 仅生成试算点。[M2_quick](kit/M2_quick.m) 按 16 行简表查原限制以内的整数预算和毫单位门槛。[M2_limits](kit/M2_limits.m) 支持附加指标。新 MATLAB 查询函数做过静态复查，表格逻辑已由 Python 核对，尚未经 MATLAB 执行验证。详情见[适用范围和复核步骤](kit/复核说明.md)。

## 5　来源与引用

本篇延续 [M2 报告](../M2/README.md)、[工况扩展研究](../M2-extension/README.md) 和 [札记 16](../note16/README.md)。包中 Recheck.cs 与参考输入沿用 zhang, chen 的[札记 16 复算材料](../note16/repro/m2_joint_r3/tails/)，原许可见 [CC BY 4.0](../note16/LICENSE.md)。参考输入仅换行格式不同。引用本篇请注明作者、标题、版本与 Git 提交号。

**English summary.** A finite catalogue admits a direct test for the switching budgets and voltage limits that keep a weight pair optimal. For 13 neutral-point weights and a fixed 6,001-point inductance grid, five competitive records establish the boundary of one unique minimizer. A separate 51-pair full-model simulation comparison shows that tightening a sliding-window budget by one turn-on changes the optimum at a 7 V limit but leaves it unchanged at 8 V. The package separates checks of published summaries from reduced-model recomputation. It makes no continuous-inductance or hardware guarantee.
