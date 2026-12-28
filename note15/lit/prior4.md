# 并列最优点移动与开关权重舍入的先例

**可保留的结论是一个有限工况反例。** 给定同一 NPC 降阶闭环，在旧点两条可写入的单轴上均无法严格改善。把开关权重的连续最优点舍入到邻近整数，单独使用会使最坏误差上升。先在另一条轴上作一次等值移动，再使用同一个整数，却能严格优于原点两条连续单轴上的最优值。这足以否定在该点将“逐轴无严格下降”作为联合最优证据。

## 五项直接对照

下表均核对了所列原文段落。检索覆盖 NPC 多权重设计、等值移动、坐标最优集选点、最大内接球和有限精度舍入。

| 已有工作 | 已覆盖的做法 | 本例应单独证明的部分 |
|---|---|---|
| Mateja Novak、Tomislav Dragičević、Frede Blaabjerg，2019，[APEC，ANN training 小节](https://vbn.aau.dk/ws/portalfiles/portal/315969528/APEC_paper_full.pdf#page=5) | 在三电平 NPC 上组合扫描三个权重，仿真 $11^3=1331$ 个组合，为神经网络提供数据。 | 联合调权已有先例。证明单轴无更优点需要覆盖未采样部分，并分别处理连续域与写入格点。 |
| Marie-Éléonore Marmion、Clarisse Dhaenens、Laetitia Jourdan、Arnaud Liefooghe、Sébastien Verel，2011，[NILS，第 3.2 节和算法 1](https://arxiv.org/pdf/1207.4450#page=5) | 在流水车间调度中沿目标等值的邻居移动，寻找存在更优邻居的位置。 | 等值移动已有先例。这里按允许任意单坐标替换来定义邻域，证明一条具体的两步路径成立。 |
| Tomáš Werner、Daniel Průša、Tomáš Dlask，2020，[CVPR，第 6.1 节式 (24) 后](https://openaccess.thecvf.com/content_CVPR_2020/papers/Werner_Relative_Interior_Rule_in_Block-Coordinate_Descent_CVPR_2020_paper.pdf) | 在凸分块坐标最小化中提倡选取相对内点，最大和扩散算例明确取最优区间中点，还比较了其余内点和端点。 | 本例的旧点和新点均在原连续区间内部。相对内点条件无法区分二者，且第二个坐标取自旧点的截面，未求新截面的精确最优解。 |
| Stephen Boyd、Lieven Vandenberghe，2004，[Convex Optimization，Chebyshev center of a polyhedron](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf#page=162) | 以最大内接球选择离边界最远的点。一维闭区间退化为取中点。 | 对连续整数码段最大化最小端距是初等离散版本。改变另一权重以后，原区间的写入裕量需重新验证。 |
| Markus Nagel、Rana Ali Amjad、Mart van Baalen、Christos Louizos、Tijmen Blankevoort，2020，[ICML，原文第 2 页](https://proceedings.mlr.press/v119/nagel20a/nagel20a.pdf#page=2) | 用含交叉项的损失说明逐项最近舍入可能次优，并在神经网络量化中考察联合舍入。 | NPC 代价含离散命令裁决及硬约束，不能沿用其局部二次解释。这里要用闭环上下界比较同一个开关码在两处的表现。 |

## 证据强度

取 $v=\lambda_v$、$q=10^6\lambda_{sw}$，以 $F$ 记 6001 个固定电感比上的最坏电流均方误差。任一工况的最大滑窗开通数超过 1777 或电容压差峰值超过 8 V 即计为无穷。旧点为 $(1.05,7423)$。

1. 固定 $q=7423$，[并列最优码](../tube/results.md)为 $n=10^6v\in\{1049495,\ldots,1050395\}$。在这些码上，$\min(n-1049495,1050395-n)$ 的唯一最大值为 450，位于 $n=1049945$。这个裕量只描述原截面的最优值保持。
2. 固定 $v=1.05$，[连续最优点之一](../qaxis/README.md)为 $q=7392.3$，最近整数为 7392。仅用 $\ell=0.7041$ 就得到 $F(1.05,7392)\ge5.189054466522$。选择这个例子无需假设 $7392.3$ 是连续最优区间的中点。
3. [组合点的完整工况记录](../verifynew/v1049945_q7392/summary.json)与两条单轴界共同给出下式，单位为 $\mathrm A^2$。

$$
\begin{aligned}
F(1.049945,7392)&\le 5.120208054780\\
&<5.121438883740\le\min_{q\ge0}F(1.05,q)\\
&<5.131853413635\le\min_{v\ge0}F(v,7423)\\
&=F(1.05,7423)=F(1.049945,7423).
\end{aligned}
$$

与较好的连续单轴最优值相比，组合点的最坏 RMSE 约低 **0.272 mA**。这项比较支持修正搜索停止条件。仅凭这个量级和一组初态，不能主张整机有显著性能收益，也无法断言中点优于其余 900 个并列码、组合点全局最优或在连续电感域内合格。

以上五项原文已覆盖各个选点思想。文献对照支持将本例定位为特定 NPC 闭环下带双轴全域界的可复算反例，未建立通用算法首创性。
