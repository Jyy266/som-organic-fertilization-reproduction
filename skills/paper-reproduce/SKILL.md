---
name: paper-reproduce
description: 自动执行本仓库中 Magid 等（2025）SOM 组成论文的 D2RS 文献结果复现，重建 Table 2 与 Figure 2、生成模拟数据、完成统计检验、输出图表和对比报告。
---

# Paper Reproduce（D2RS 文献结果复现）

## 任务目标

当用户要求运行、重建、更新或验证本仓库的论文复现时，直接执行本 Skill，不要只输出方案或代码示例。

完成以下闭环：

1. 从开放获取论文中提取原文 Table 2 和 Figure 2。
2. 把原始提取、数字化、热稳定性核对和模拟重复数据分表保存。
3. 按课程固定规则生成模拟重复数据。
4. 运行 Levene 检验、单因素 ANOVA、Tukey HSD、LSD 和 Duncan。
5. 重建 Table 2、Figure 2 和显著性敏感性图。
6. 生成复现对比结果和 Markdown 报告。
7. 运行自动验收；失败时定位并修复，不能跳过验收。

## 固定参考文献与范围

- 作者：Jakob Magid, Gerald Jandl, Dorette Sophie Müller-Stöver, Peter Karl Leinweber
- 题目：*The effect of long-term, extremely high organic fertilization on the composition of soil organic matter*
- 期刊：*Soil & Tillage Research*, 2025, 253, 106661
- DOI：`10.1016/j.still.2025.106661`
- 原文 PDF：`paper/magid-2025.pdf`
- 引文：`paper/citation.bib`
- 许可：CC BY 4.0
- 处理代码：`NPK`（化肥对照）、`SA`（污水污泥）、`CMA`（牛粪）、`CHA`（生活垃圾堆肥）
- 田间设计：随机区组，`n_plot=3`

核心复现只包括：

- Table 2：9 类 Py-FIMS 化合物 `%TII` 的四处理均值、标准差和原文上标字母。
- Figure 2：NPK 与 CHA 的 Py-FIMS 质谱，`m/z=15–900`。

限定核对只包括：

- Figure 4/5：原文报告的热稳定性数值、排序和定性结论。
- 不数字化 Figure 4/5 曲线，不把 Figure 4/5 放入模拟重复表。

原论文其他内容，如 Figure 3 的 PCA、粒径/密度分组和 Figure 5 的 POM 数值，不在本课程当前核心数字化复现范围内。

## 不可违反的 D2RS 规则

以下规则是硬约束，任何脚本更新都不得改变：

1. 所有缺失值写字面量 `NA`，不能写 `0`、空字符串或隐式空单元。
2. `is_synthetic` 只允许小写 `true` 或 `false`。
3. 原始提取表和模拟重复表必须分文件保存，不能合并。
4. 原始提取、图 2 数字化和热稳定性核对数据全部为 `is_synthetic=false`。
5. 模拟重复数据全部为 `is_synthetic=true`。
6. 处理代码只允许 `NPK`、`SA`、`CMA`、`CHA`。
7. 模拟参数固定为：

```text
n_sim = 3
random_seed = 106661
z = [-1, 0, 1]
simulated_value = source_mean + z * source_sd
```

8. 标准差为 `NA` 时，模拟值必须保持 `NA`，状态写 `not_estimable`。
9. 不得用曲线像素点冒充生物学重复。
10. 不得从原文缺失信息反向编造显著性字母或标准误。
11. 统计主流程固定为：

```text
Levene 方差齐性检验
→ 单因素 ANOVA
→ Tukey HSD
```

12. LSD 和 Duncan 只作为敏感性分析，单独保存，不替代 Tukey HSD。
13. 每个 `compound_class_code` 独立检验，不跨化合物类别合并数据。
14. CHA 在原文 Table 2 中没有印出显著性字母时，保持 `NA`，比较状态写 `not_verifiable`。
15. Figure 2 只显示 NPK 和 CHA，且未给出单峰标准差。特征峰 `source_sd` 保持 `NA`，保留 `not_estimable` 审计行，不做四处理峰值 ANOVA。
16. 所有使用模拟数据的图、图注、报告和网页必须原样包含：

> 本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。

## 输入数据规范

### 1. Table 2 原始表

文件：`data/raw/table02_pyfims_compound_classes.csv`

必须包含：

```text
extract_id
paper_id
doi
source_type
source_locator
treatment_code
compound_class_code
compound_class_name_en
compound_class_name_zh
unit
mean_value
sd_value
n_reported
significance_group
is_synthetic
notes
```

规则：

- `source_type=reported_table`
- `unit=percent_tii`
- 每个处理 × 化合物类别一行，共 36 行。
- 均值、标准差和原文上标字母逐项来自 Table 2。
- CHA 的上标字母在原文中没有显示，写 `NA`。

### 2. Figure 2 全谱曲线表

文件：`data/raw/figure02_mass_spectra_curves.csv`

`paper/magid-2025.pdf` 第 6 页的 Figure 2 有 NPK（a）和 CHA（b）两个矢量质谱。提取两个面板中各 886 条峰线，对应 `m/z=15–900`。

每条记录保存：

```text
extract_id
paper_id
doi
figure_id
panel_id
treatment_code
source_image_file
source_image_sha256
curve_role
m_z
ion_intensity
digitization_method
digitization_uncertainty
is_synthetic
notes
```

曲线强度通过 PDF 坐标轴线性换算为 `%TII`，不是人工随意估读。两个处理合计 1772 行。

### 3. Figure 2 标志峰表

文件：`data/raw/figure02_peak_intensities.csv`

原文明确列出的 16 个标志峰：

```text
CHYDR: 60, 84, 96, 110, 126
PHLM: 178, 194, 208, 222, 234
LIPID: 256, 278, 294, 308, 394, 408
```

每个峰对 NPK、CHA 各一行，共 32 行。`source_mean` 从矢量谱线读取；`source_sd=NA`，因为原文没有显示单峰误差线或标准差。

### 4. Figure 4/5 热稳定性限定表

文件：`data/raw/figure04_figure05_thermostability_check.csv`

只允许记录：

- 原文明确给出的数值和单位；
- 原文明确写出的排序；
- 显著性字母或定性关系；
- 原文位置。

禁止：

- 数字化 Figure 4/5 曲线；
- 从图中曲线像素估计均值或方差；
- 把热稳定性数据写入模拟重复表；
- 因论文原文的限制而添加未报告的数值。

### 5. 模拟重复表

文件：`data/synthetic/replicated_samples.csv`

Table 2：

- 36 条原始均值/标准差记录；
- 每条生成 3 行，共 108 行有效模拟观测；
- 每组的 z 顺序由随机种子 `106661` 固定。

Figure 2：

- 32 条标志峰原始记录各生成 3 条审计行，共 96 行；
- 因 `source_sd=NA`，这些行的 `simulated_value=NA`、`simulation_status=not_estimable`。

合计 204 行，其中 `108` 行 `simulated`、`96` 行 `not_estimable`。

## 自动执行流程

### 第 1 步：识别项目根目录

本 Skill 位于：

```text
<repo>/skills/paper-reproduce/SKILL.md
```

脚本自动以 `skills/paper-reproduce/scripts` 的上三级目录作为项目根目录。不得把论文 PDF、数据或输出写到系统临时目录后遗失。

### 第 2 步：检查运行环境

使用：

```powershell
python -m pip install -r analysis\requirements.txt
```

依赖见 `analysis/requirements.txt`。如果执行环境已有项目虚拟环境，优先使用：

```powershell
<repo>\.venv\Scripts\python.exe
```

### 第 3 步：运行自动入口

调用本 Skill 的程序应执行：

```powershell
python skills\paper-reproduce\scripts\run_reproduction.py
```

该入口会按顺序执行：

```text
analysis/extract_sources.py
→ analysis/analyze.py
→ analysis/build_site.py
→ analysis/validate_outputs.py
```

并自动完成：

1. 重新核对论文 PDF 的 SHA-256。
2. 从 PDF 矢量峰线重建 Figure 2 的 1772 条曲线记录。
3. 重新生成 Table 2 的 36 条原始记录。
4. 生成 32 条标志峰和 7 条热稳定性限定记录。
5. 生成 204 行模拟/审计记录。
6. 执行 Levene、ANOVA、Tukey、LSD、Duncan。
7. 生成对比、敏感性汇总、图表和报告。
8. 生成 GitHub Pages 首页、对比矩阵图和课程提交说明。
9. 运行全部断言，包括本地链接和页面内容校验。

### 第 4 步：处理失败

- 依赖缺失：安装 `analysis/requirements.txt` 后重跑。
- PDF 缺失：要求用户提供 `paper/magid-2025.pdf`，不能用摘要或二次文章替代。
- PDF 哈希变化：停止执行并报告，防止静默使用错误版本。
- 行数或约束断言失败：修复脚本或数据后重新运行；不得降低验收标准。
- 字体缺失：安装或指定支持中文的字体，但不得删除中文强制声明。
- 任何脚本生成空字符串代替 `NA`：视为失败。

## 统计实施细节

每个化合物类别独立处理：

1. 读取 4 个处理各 3 个模拟值。
2. 描述每个处理的均值与标准差。
3. 用中位数中心化的 Levene 检验检验方差齐性。
4. 用 `scipy.stats.f_oneway` 计算单因素 ANOVA 的 F 与 p。
5. 用 Tukey HSD 计算六组处理两两比较。
6. 用合并误差均方的两两 t 检验计算 LSD。
7. 用 Duncan 多重极差检验计算敏感性结果。
8. 保留 `analysis_status=complete`。
9. 若任一处理样本数小于 2 或有缺失，写 `not_estimable`，不填 0。

原文比较只对双方均有上标字母的处理对执行：

- 字母集合有交集 → 原文不显著；
- 字母集合无交集 → 原文显著；
- 任一方为 `NA` → 原文显著性和 Tukey 对比状态均为 `NA`/`not_verifiable`。

## 结果校验标准

运行完成后必须全部满足：

### 结构与行数

| 文件 | 必须满足 |
| --- | --- |
| `paper_metadata.csv` | 1 行，DOI、种子、PDF 哈希正确 |
| `table02_pyfims_compound_classes.csv` | 36 行 |
| `figure02_mass_spectra_curves.csv` | 1772 行：NPK 886 + CHA 886 |
| `figure02_peak_intensities.csv` | 32 行：2 处理 × 16 标志峰 |
| `figure04_figure05_thermostability_check.csv` | 至少 7 条限定核对记录 |
| `replicated_samples.csv` | 204 行：108 simulated + 96 not_estimable |
| `statistical_results.csv` | 54 行：9 类别 × 6 处理对 |
| `reproduction_comparison.csv` | 54 行 |
| `data_dictionary_zh.csv` | 覆盖以上所有字段，当前 141 行 |

### 值域与学术诚信

- 原始、曲线、标志峰、热稳定性表：`is_synthetic` 全部为 `false`。
- 模拟、统计、比较表：`is_synthetic` 全部为 `true`。
- 无空单元。
- 随机种子全部为 `106661`。
- `n_sim` 全部为 `3`。
- `z_value` 集合严格为 `{-1, 0, 1}`。
- Table 2 模拟行的 `source_mean + z * source_sd` 必须等于 `simulated_value`。
- Figure 2 峰表的 `source_sd` 全部为 `NA`。
- Figure 2 模拟审计行的 `simulated_value` 全部为 `NA`。
- 所有有效模拟行和报告必须包含完整强制声明。
- 报告不得写“作者原始数据”“完全恢复原始重复”等误导性表述。

### 统计与图形

- 9 个化合物类别均生成 Levene、ANOVA、Tukey、LSD、Duncan 结果。
- Levene、ANOVA、Tukey、LSD、Duncan 不出现 `NaN`、空值或 0 占位。
- 报告包含 ANOVA、敏感性汇总和原文对比状态。
- Table 2 图为 3 × 3 分组柱状图，柱为原文均值和 SD。
- Figure 2 图为 2 面板质谱，`m/z` 范围 0–900，相对强度约 0–1.4。
- 每张模拟数据图含完整中文强制声明。
- 敏感性图比较 Tukey、LSD、Duncan 的显著对数。

### 最终命令

```powershell
python skills\paper-reproduce\scripts\run_reproduction.py
```

只有脚本返回码为 0 且输出 `Validation passed.`，才可向用户报告复现流程完成。

## 输出文件清单

### 九个核心表

1. `data/raw/paper_metadata.csv`
2. `data/raw/table02_pyfims_compound_classes.csv`
3. `data/raw/figure02_mass_spectra_curves.csv`
4. `data/raw/figure02_peak_intensities.csv`
5. `data/raw/figure04_figure05_thermostability_check.csv`
6. `data/synthetic/replicated_samples.csv`
7. `results/statistical_results.csv`
8. `results/reproduction_comparison.csv`
9. `docs/data_dictionary_zh.csv`

### 统计与图表

- `results/sensitivity_summary.csv`
- `results/reproduction_status_matrix.png`
- `results/table02_reproduction.png`
- `results/figure02_reproduction.png`
- `results/sensitivity_summary.png`

### 报告与代码

- `reports/reproduction_report.md`
- `index.html`
- `.nojekyll`
- `docs/course_submission.md`
- `analysis/build_site.py`
- `analysis/extract_sources.py`
- `analysis/analyze.py`
- `analysis/validate_outputs.py`
- `analysis/run_all.py`
- `paper/citation.bib`
- `paper/magid-2025.pdf`

## 用户可见的完成报告

执行成功后，向用户简要报告：

- Table 2、Figure 2 和模拟数据行数；
- 9 类 ANOVA、Levene、Tukey 的运行状态；
- 一致、不一致、不可验证的组合数；
- 三种多重比较的敏感性差异；
- 输出文件链接；
- `Validation passed.` 的实际验收结果。

不要只发送命令。调用本 Skill 时应实际运行入口脚本、检查输出并在失败时迭代修复。
