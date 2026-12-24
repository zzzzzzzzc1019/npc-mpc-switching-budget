# 札记 8　参数写入有时间偏差时，目标命令最多需要多改几次参数？

**Local bounds on the number of parameter changes under integer cut-time jitter**

[zzzzzzzzc1019](https://github.com/zzzzzzzzc1019) · [证明与反例](proof.md) · [已有理论与还原](comparison.md) · [上一份札记](../note7/README.md)

本札记公开一个可反驳的离散优化命题、边界构造和三组计算。未经过独立同行评审，不主张首创或实机保证。

## 结论

固定一套 d 个参数值和各拍允许集合 $X_i$。给定任何无偏移参考表，记其参数变化位置为 P，位置 p 的左右码为 $a_p,b_p$。允许各变化时刻独立偏移最多 J 拍，或同时平移同一整数拍数，$J\ge1$。要求每种实现均有序且无空段。若有鲁棒可行表，最少更新次数满足

$$
K_J^\sigma\le |P|+\sum_{p\in P}\min\left(\kappa_\sigma,
\left|(X_{p-1}\cap X_p)\setminus\{a_p,b_p\}\right|\right),
\qquad
\kappa_{\rm ind}=2,\quad\kappa_{\rm com}=2J.
$$

核心计数是每个原始边界还能使用多少种额外参数。固定 d 和 J、允许时域长度变化、只比较正分母且相应鲁棒问题有解的实例，两个最坏倍率分别是 $\min(d-1,3)$ 和 $\min(d-1,2J+1)$。若两次优化可以各自重选两种参数，一般集合上的倍率可以无界。详见[完整证明](proof.md)。

## 三个实例

以下均考察独立偏移。只计决策 30 至 3999 的内部变化，首码免费。J 移动的是参数生效拍，采样、开关命令的一拍锁存及物理施加时序保持不变。参数只经命令影响后续状态时，相同初态、输入及命令前缀逐拍归纳得到相同状态。若有额外参数记忆或反馈路径，应重新建模。

|输入|无偏移最少次数|统一界|给定参考表的局部界|所有无偏移最优表中最小的局部界|最后可行 J|该 J 的最少次数|
|---|---:|---:|---:|---:|---:|---:|
|D 三码集合|2|4|3|3|53|3|
|札记 7 路径 A 的四码内包|3|9|5|4|30|3|
|札记 7 路径 B 的五码内包|4|12|9|6|30|4|

优化参考表能进一步收紧局部界。D 取等，A、B 均未取等。局部上界既不能替代可行性检验，也不能单独确定最大 J。下述三个字典、幅值扰动与参数域有区别，表格不用于比较三条轨迹的优劣。

### D　随附的离散请求实例

[D3.csv](D3.csv) 将 3970 拍无损压缩为 35 个常值区间，起止编号均包含。掩码的低三位依次表示 $z=2^{23}\varepsilon$ 为 12807、12717.75、12763。输入是历史 D 记录导出的集合，原生参数单位为 $2^{-25}$，原生域为整数 50859 至 51348，每次允许原生整数误差 ±12。对历史左闭右开区间的内外包均验证全部 25 个值，得到相同掩码。[转换程序](extract.py) 需要本地历史区间文件。公开掩码足以独立复算此处的组合命题，未附 D 原电路积分文件。D 曾有压差越界记录，复现它不提供物理达标证明。

参考表按上述三值依次使用，切点 1348、1585。两项局部附加量为 1、0。冲突对 (1347,1584)、(1584,1692) 需要两个不交的切点窗口。J 达到 31 时，(870,1408) 的必要窗口也与两者不交。J 达到 54 时，(1584,1692) 的必要窗口为空。J=30 时用切点 1378、1638，J=53 时用 1355、1531、1639 并依次选第一、第三、第二、第三码。因此最少次数在 J 为 0 至 30 时为 2，在 31 至 53 时为 3，更大时无解。

### A 与 B　已有合格路径的内包重算

从[原公开模型](../note7/proof.md)重新生成两份逐拍内包，在其连续电感比小区间 $[0.7,0.700002]$ 使用下列固定字典，码值精确，无额外幅值误差。按 $z=2^{23}\varepsilon$ 表示，A 使用 (12837,12715,12820,12770)，B 再加入 12761。参考表按列举顺序写入，A 在 587、698、1283 改变，B 再在 1745 改变。

两份内包中，526 和 587 的可用码不交，故 J=31 已不可行。J=30 的见证切点为 A 的 557、618、1104，B 再加 1775，均按原码顺序。这是在给定内包上的精确判定。内包可能漏掉实际允许的码，故 J=31 的失败不自动证明原连续模型无解。札记 7 的物理结论沿用其降阶模型和假设，未据此推断硬件性能。

## 复算

在仓库根目录运行以下命令，Python 3.10 及以上，保留断言。第一条只需标准库，直接检验 D 和 720 组小规模名义字、实际偏移对照。第二至四条使用此前的模型复建 A、B。最后一条为可选的 NumPy 穷举。

~~~sh
python -B note8/verify.py
python -B note7/verify7.py
python -B note7/crosscheck.py
python -B note8/verify.py note7/generated
python -B note8/exhaust.py
~~~

[逐拍状态机输出](verified.txt) · [小规模穷举输出](exhaust.txt) · [逐拍程序](verify.py) · [批量程序](exhaust.py)

穷举覆盖五组 $(d,n,J)$ 的全部非空请求序列，共 13,816,769 组带 J 的输入，每组均检验两种偏移语义。相同请求序列在不同 J 下分别计数。正分母且鲁棒可行的共同平移、独立偏移实例分别为 887,386 和 797,530。两种语义下都没有发现局部上界的反例。样本长度有限，不能由比例推断长时域表现。直接移动实际切点的测试和批量状态机测试分开报告，数值检查不替代证明。

## English abstract

For a fixed finite alphabet, a request set at each sample specifies the codes that reproduce a given command. We bound the minimum number of code changes under adversarial integer perturbations of preselected change times. Each nominal boundary contributes at most the number of additional symbols available on both sides, capped at two for independent jitter or twice the radius for a common shift. We give tight worst-case ratios, a counterexample for separately redesigned alphabets, and three discrete traces. The bound is attained on one trace and remains conservative on two others. Prior work already covers offline handovers and shortest paths under interval shrinking. We invite references to equivalent local comparison inequalities and counterexamples under the stated quantifiers.
