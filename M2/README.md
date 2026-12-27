# M2 研究报告 1.0.0

**三电平 NPC 预测控制的解析权重反求与有限网格最优性认证**

Analytical Weight Inversion and Certified Finite-Grid Design for Three-Level NPC Predictive Control

zhang, chen · 2026-12-27 · [PDF，19 页](M2-report-v1.0.pdf) · [网页全文](report.md) · [复核与查新记录](AUDIT.md) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25684651) · [CC BY 4.0](LICENSE.md)

**研究问题**　原加权代价函数固定后，能否从每个滑动窗口的物理开通预算反求开关权重？重新闭环后，如何排除每一组可能更好的参数？

| 条件 | 能回答的问题 | 主要证据 |
|---|---|---|
| 固定候选表、同分取编号较小者 | 满足全部重叠窗口的首个可写权重 | 三道有开闭端点的门限、窗内顺序统计量及跨窗最大值 |
| 从统一快照重启降阶闭环 | 某组参数在指定集合内是否唯一最优 | 相同命令前缀、违规证据、最坏损失的严格上下界 |
| 原有整机仿真 | 已测参数在各自覆盖的工况下是否过关 | 五组共同七工况对照及 33 组后续验证的派生数据 |

在中点权重 0.30 至 1.50 的 25 个取值、开关码 4000 至 7800 的 3801 个整数和 601 个电感比例上，唯一胜者为 **(0.90, 0.007054)**。在这个降阶试验中，最大滑窗开通 1775 次，压差峰值约 7.802481 V，最坏三相电流 RMSE 约 2.219612 A。加入电感比例 1.2978，开通达到 1793 次，超过预算 1777。整机该点却只有 1758 次。读者应同时引用适用范围与反例。

核心贡献在于把同一 NPC 的开通计量、同分规则、冻结反求与重新闭环后的参数排除放在一起检验。保序回归、保持同一决策历史的区间和提前停止均有明确先例。直接反求在本次等查询数对照中也未胜过二分。本文为公开技术报告，未经过期刊同行评审。

## Reproduce the report

The report is in Chinese with an English abstract. It covers a finite, deterministic reduced model and derived full-model data. It does not certify continuous-domain optimality, hardware safety or a universal advantage over bisection. See [the audit register](AUDIT.md) for evidence levels, model assumptions and prior work.

Use Python 3.10+ with assertions enabled. No third-party library or MATLAB installation is needed for these commands. Start in the repository root or the directory containing the extracted `M2` and `note*` folders. Run each group separately.

```sh
python -B M2/verify.py quick
python -B M2/verify.py extended
python -B M2/verify.py replay
```

- **quick** checks the lexicographic pooling identity, ties, empty groups, zero-loss regression, finite ranking, pruning counts and the simulation tables. It also checks selected model traces.
- **extended** recomputes the feedback cycles, counterexamples, local inductance intervals and timing interventions, and checks the 33 confirmation runs from their derived records.
- **replay** is computationally intensive. It recomputes 601 winner trajectories, 466 supplemental records and all 38,808 three-anchor terminal intervals. It uses no claims about unobserved continuous regions. For parallel execution, replace the last command by the sharding instructions in [AUDIT.md](AUDIT.md).
- For just the new independent checks run `python -B M2/check_m2.py` and `python -B M2/evidence.py`. Checks use assertions and fail on mismatched results. No commands launch a physical controller, MATLAB or Simulink.

The Zenodo companion archive provides a SHA-256 manifest and the inputs for these checks. Raw MAT files, machine-specific paths and the Simscape model are excluded. The report supersedes the old zero-loss edge case of [Note 12](../note12/proof.md). The original positive-loss comparisons are unaffected.

## Citation

zhang, chen (2026). *Analytical Weight Inversion and Certified Finite-Grid Design for Three-Level NPC Predictive Control* (Version 1.0.0). Zenodo. [https://doi.org/10.5281/zenodo.25684651](https://doi.org/10.5281/zenodo.25684651)

[Download the BibTeX entry](M2.bib). AI assistance was used for mathematical checks, programming, literature comparison and preparation of the report.
