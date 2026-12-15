# Magid et al. (2025) SOM 组成数据分析复现

本项目复现 *Soil & Tillage Research* 253 (2025) 106661 中 Table 2 的 Py-FIMS 化合物类别组成，并重建 Figure 2 的 Py-FIMS 质谱。

> 本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。

## 复现范围

- 核心：Table 2（9 类 Py-FIMS 化合物 `%TII` 的均值、标准差和原文显著性字母）。
- 核心：Figure 2（NPK 与 CHA 的 Py-FIMS 质谱，`m/z=15–900`）。
- 限定：Figure 4/5 只记录原文热稳定性数值和定性结论，不做数字化复现。
- 统计：Levene 检验、单因素 ANOVA、Tukey HSD；LSD 与 Duncan 作为敏感性分析。
- 模拟：`n_sim=3`、`random_seed=106661`、`z=[-1,0,1]`、`value=mean+z×sd`。

## 运行

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r analysis\requirements.txt
.\.venv\Scripts\python.exe analysis\run_all.py
.\.venv\Scripts\python.exe analysis\validate_outputs.py
```

## 九个核心数据表

1. `data/raw/paper_metadata.csv`
2. `data/raw/table02_pyfims_compound_classes.csv`
3. `data/raw/figure02_mass_spectra_curves.csv`
4. `data/raw/figure02_peak_intensities.csv`
5. `data/raw/figure04_figure05_thermostability_check.csv`
6. `data/synthetic/replicated_samples.csv`
7. `results/statistical_results.csv`
8. `results/reproduction_comparison.csv`
9. `docs/data_dictionary_zh.csv`

额外结果：

- `results/sensitivity_summary.csv`
- `results/table02_reproduction.png`
- `results/figure02_reproduction.png`
- `results/sensitivity_summary.png`
- `results/reproduction_status_matrix.png`
- `index.html`
- `docs/course_submission.md`
- `reports/reproduction_report.md`

## 重要限制

- Table 2 的 CHA 行没有印出显著性上标字母，因此涉及 CHA 的原文显著性记为 `NA`，不反向推断。
- Figure 2 显示 NPK 和 CHA 两条质谱，没有单峰标准差，因此特征峰 `source_sd` 为 `NA`；保留 96 行审计记录，但不计算峰值 ANOVA。
- Figure 2 曲线来自开放获取 PDF 的矢量峰线，不是作者仪器原始数据。
- 模拟重复只能复现统计流程，不能代替作者的原始观测。
