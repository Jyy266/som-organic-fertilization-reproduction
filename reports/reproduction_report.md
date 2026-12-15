# Magid et al. (2025) SOM 组成复现报告

> 本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。

## 1. 文献信息

- 题目：The effect of long-term, extremely high organic fertilization on the composition of soil organic matter
- 作者：Jakob Magid、Gerald Jandl、Dorette Sophie Müller-Stöver、Peter Karl Leinweber
- 期刊：*Soil & Tillage Research*，2025，253，106661
- DOI：`10.1016/j.still.2025.106661`
- 试验：丹麦 CRUCIAL 长期定位试验，随机区组，3 个田间重复
- 处理：`NPK`、`SA`、`CMA`、`CHA`

## 2. 数据来源与重建边界

开放获取论文在 Table 2 中直接报告 4 个处理、9 类 Py-FIMS 化合物的均值与标准差，并给出显著性上标字母。原始小区观测值、仪器原始谱矩阵和分析代码未随论文公开。

本项目将 Table 2 的均值和标准差逐项录入原始提取表，并按课程规范构造模拟重复：

```text
random_seed = 106661
n_sim = 3
z = [-1, 0, 1]
value = mean + z × sd
```

Figure 2 包含 NPK 和 CHA 两个典型处理的全谱。项目从开放获取 PDF 的矢量峰线中提取每处理 886 个 `m/z=15–900` 的相对强度，共 `1772` 行曲线记录。Figure 2 没有给出单峰标准差，因此特征峰 `source_sd` 保持 `NA`，不进入四处理 ANOVA。

Figure 4 和 Figure 5 未进行数字化；只录入原文明确报告的热稳定性数值、排序与定性描述。

## 3. 原始提取表概况

- Table 2：`36` 条处理 × 化合物汇总记录。
- Figure 2 全谱曲线：`NPK=886`，`CHA=886`。
- Figure 2 标注特征峰：`32` 条，`source_sd` 全部为 `NA`。
- 模拟重复表：`204` 行，其中 Table 2 可估计记录产生 `108` 行，Figure 2 峰强审计记录 `96` 行。

## 4. 统计方法

- Levene 方差齐性检验（中位数中心化）。
- 单因素方差分析。
- Tukey HSD 主多重比较。
- LSD、Duncan 作为敏感性分析，不替代 Tukey HSD。
- 以 `compound_class_code` 为独立分析单位，不跨化合物类别合并检验。
- `n_sim=3`，随机种子 `106661`。

## 5. ANOVA 与 Levene 结果

| variable_code | levene_statistic | levene_p_value | anova_f | anova_p_value |
| --- | --- | --- | --- | --- |
| ALKY | 0.09224318658 | 0.9622370427 | 10.63522013 | 0.003641525704 |
| CHYDR | 1.728735632 | 0.2381524451 | 16.7 | 0.0008344089987 |
| FATTY | 0.3076923077 | 0.8193841269 | 60.61538462 | 7.627882257e-06 |
| LDIM | 0.8888888889 | 0.4871826172 | 8.8 | 0.006492485425 |
| LIPID | 1.11827957 | 0.3973516293 | 11.67741935 | 0.002711757907 |
| NCOMP | 1.801801802 | 0.2247249931 | 12.16216216 | 0.002380985219 |
| PEPTI | 1.219373219 | 0.363870016 | 14.56410256 | 0.001321330893 |
| PHLM | 0.9174311927 | 0.4748555622 | 39.81651376 | 3.723176056e-05 |
| SUBER | 2.666666667 | 0.1188786594 | 17.5 | 0.0007114243125 |

## 6. 原文显著性字母与 Tukey HSD 对比

正文对比统计：`{'not_verifiable': 27, 'consistent': 15, 'inconsistent': 12}`。

完整逐对结果见 `results/reproduction_comparison.csv`。CHA 在原文 Table 2 中没有印出显著性字母，因此所有涉及 CHA 的原文显著性均记为 `NA`，比较状态记为 `not_verifiable`，不能反向推断。

## 7. 敏感性分析

| variable_code | tukey_significant_pairs | lsd_significant_pairs | duncan_significant_pairs |
| --- | --- | --- | --- |
| ALKY | 3 | 3 | 3 |
| CHYDR | 4 | 5 | 5 |
| FATTY | 5 | 5 | 5 |
| LDIM | 3 | 3 | 3 |
| LIPID | 3 | 3 | 3 |
| NCOMP | 3 | 4 | 4 |
| PEPTI | 3 | 5 | 5 |
| PHLM | 5 | 5 | 5 |
| SUBER | 4 | 4 | 4 |

完整结果见 `results/statistical_results.csv` 和 `results/sensitivity_summary.csv`。

## 8. 复现结论

1. Table 2 的均值、标准差和数据结构已完整提取；9 类化合物的原始显著性方向和主要处理排序可以核对。
2. 模拟重复严格服从 `mean+z×sd`；由于只有一个均值和标准差、3 个点完全对称，组内方差与原文标准差一致，但这不等于作者原始重复观测值。
3. Tukey、LSD、Duncan 对同一组模拟数据的显著对数可能不同，恰好说明敏感性说明的必要性。
4. Figure 2 的 886 个连续 `m/z` 峰强已由 PDF 矢量线条重建；峰形和处理间峰强差异可复现。
5. Figure 2 单峰无标准差，CHA Table 2 又未印出显著性字母，因此这些部分只能做图像和定性复现，不能计算四组推断统计。
6. Figure 4/5 仅作数值与定性核对，未进行曲线数字化。

## 9. 输出文件

- `data/raw/paper_metadata.csv`
- `data/raw/table02_pyfims_compound_classes.csv`
- `data/raw/figure02_mass_spectra_curves.csv`
- `data/raw/figure02_peak_intensities.csv`
- `data/raw/figure04_figure05_thermostability_check.csv`
- `data/synthetic/replicated_samples.csv`
- `results/statistical_results.csv`
- `results/reproduction_comparison.csv`
- `docs/data_dictionary_zh.csv`
- `results/table02_reproduction.png`
- `results/figure02_reproduction.png`
- `results/sensitivity_summary.png`
