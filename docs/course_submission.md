# 课程项目说明：长期超高量有机施肥下 SOM 组成的文献结果复现

## 一、课题背景

土壤有机质是农田碳汇和土壤质量的重要组成部分。长期施用有机物料不仅改变土壤有机碳总量，也会改变其分子化学组成、热稳定性以及颗粒态和矿物结合态的分配。因此，判断不同有机改良材料是否增加“稳定碳”，不能只看 SOC 总量，还需要分析 SOM 的组成与稳定性。

本项目选取 Magid 等发表于 *Soil & Tillage Research*（2025，253，106661）的论文：

> The effect of long-term, extremely high organic fertilization on the composition of soil organic matter

论文基于丹麦 CRUCIAL 长期定位试验。试验 2003 年启动，2019 年取样，设置 NPK 化肥对照及三类加速施用的有机物料：污水污泥（SA）、牛粪（CMA）和生活垃圾堆肥（CHA）。处理采用随机区组设计，每个处理包含 3 个田间重复。

论文利用热解场离子化质谱（Py-FIMS）分析 SOM 的分子组成和热稳定性，并结合粒径/密度分组研究有机碳的物理分配。论文结果显示，有机物料会改变木质素二聚体、脂类、游离脂肪酸、碳水化合物和含氮化合物等组分的相对丰度；不同形态和热稳定组分的积累能够反映有机投入对稳定 SOM 的不同贡献。

## 二、复现思路

### 1. 复现范围

按照 D2RS 课程要求，本项目锁定以下范围：

- 核心复现：原文 Table 2，即 9 类 Py-FIMS 化合物占 `%TII` 的四处理均值、标准差和原文显著性上标字母。
- 核心复现：原文 Figure 2，即 NPK 与 CHA 的 Py-FIMS 质谱。
- 限定核对：Figure 4/5 只记录热稳定性数值、处理排序和定性结论，不做曲线数字化。
- 原文其他分析，例如 PCA、粒径/密度分组和 POM 化合物类别，只作为背景说明，不进入本次核心数字化复现。
- 不把论文未测定的酶活、矿化率或培养降解率补入数据表。

### 2. 数据来源与模拟边界

当前未发现作者公开的原始小区观测、仪器原始谱矩阵和分析代码。论文为开放获取，Table 2 直接给出均值和标准差，Figure 2 提供可与表格相互核对的 Py-FIMS 质谱。

项目分开保存：

1. 原文 Table 2 人工转录表；
2. 从 PDF 矢量峰线提取的 Figure 2 曲线表；
3. Figure 2 标志峰强度表；
4. Figure 4/5 热稳定性限定核对表；
5. 模拟重复观测表。

模拟规则固定为：

```text
n_sim = 3
random_seed = 106661
z = [-1, 0, 1]
simulated_value = source_mean + z * source_sd
```

由于 `[-1, 0, 1]` 的均值为 0、样本标准差为 1，模拟数据的组内均值和样本标准差会精确恢复原文报告值。这只保证统计流程可复现，不代表恢复了作者原始重复观测。

原始提取表全部为 `is_synthetic=false`，模拟表和模拟结果表全部为 `is_synthetic=true`。项目所有缺失值统一使用 `NA`，不使用 0 代替。

### 3. 统计分析

对每个 Py-FIMS 化合物类别独立执行：

1. Levene 方差齐性检验；
2. 单因素方差分析；
3. Tukey HSD 多重比较；
4. LSD 和 Duncan 敏感性分析。

Tukey HSD 是课程规定的主多重比较方法。LSD 和 Duncan 只用于说明不同事后检验对结论的影响，不替代 Tukey HSD。

原文比较遵循审慎原则：

- 只有当两个处理在原文 Table 2 中都印有显著性字母时才进行对比；
- 若字母有交集，判为原文不显著；无交集判为原文显著；
- CHA 在原文表中没有印出字母，因此涉及 CHA 的 27 个处理对记为 `not_verifiable`；
- 不根据均值大小反向推断缺失的显著性字母。

## 三、Skill 设计

### 1. 位置与调用

自定义 Skill 位于：

```text
skills/paper-reproduce/SKILL.md
```

自动执行入口：

```text
skills/paper-reproduce/scripts/run_reproduction.py
```

脚本根据自身路径自动定位仓库根目录。若当前 Python 已具备依赖则直接运行；若依赖缺失，则使用项目虚拟环境或按 `analysis/requirements.txt` 自动准备环境。

### 2. Skill 包含的硬约束

`SKILL.md` 写明了：

- 任务目标与固定参考文献；
- 原始数据输入规范；
- `NA`、`is_synthetic` 和处理代码规则；
- 固定模拟种子、z 值和构造公式；
- Figure 4/5 限定范围；
- 统计检验顺序；
- CHA 字母缺失和 Figure 2 单峰方差缺失的处理方式；
- 完整强制声明；
- 行数、字段、值域、统计和图形验收标准；
- 全部输出文件与失败处理规则。

### 3. 自动闭环

调用 Skill 后自动执行：

```text
论文与 PDF 校验
→ Table 2 提取
→ Figure 2 矢量峰提取
→ Figure 4/5 限定核对
→ 模拟重复构造
→ Levene/ANOVA/Tukey/LSD/Duncan
→ 原文对比
→ 绘图与报告
→ 网站生成
→ 自动验收
```

只有自动验收输出 `Validation passed.` 后，Skill 才能报告执行完成。

## 四、复现结果说明

### 1. 数据和图表

- Table 2 原始提取：36 条，即 4 个处理 × 9 类化合物。
- Figure 2 质谱：NPK 和 CHA 每个处理 886 个 `m/z` 点，共 1772 条曲线记录。
- Figure 2 标志峰：2 个处理 × 16 个原文标志峰，共 32 条。
- 模拟/审计记录：204 行，其中 108 行为 Table 2 有效模拟观测，96 行为 Figure 2 的 `not_estimable` 审计行。
- 统计分析结果：54 行，即 9 类化合物 × 6 个处理两两比较。
- 复现对比结果：54 行。
- 中文数据字典：141 行。

### 2. 均值与标准差匹配

自动验收结果如下：

```text
Table 2 original mean/SD/significance match: 36/36
Simulation mean/SD match original Table 2: 36/36
```

9 类化合物的 Levene 检验均未拒绝方差齐性，单因素 ANOVA 均达到 0.05 显著水平。

### 3. 原文显著性与 Tukey 对比

在原文给出字母的处理对中：

- 一致：15 组；
- 不一致：12 组；
- 不可验证：27 组，均因至少一方涉及 CHA 且原文没有印出字母。

出现不一致的原因主要包括：

- 模拟数据按 `mean + z×sd` 生成，只恢复均值和方差，不恢复原始偏态、异常值或组内样本顺序；
- 论文只说明采用 ANOVA 和显著性字母，未公开原始数据、完整后验参数或计算代码；
- Tukey HSD 是课程统一采用的主方法，可能与原文实际后验检验的显著对数不完全相同。

因此，本项目将 Tukey 不一致如实报告，不调整模拟值以迎合原文字母。

### 4. 敏感性分析

LSD、Duncan 与 Tukey HSD 在 6 类化合物上的显著对数一致；在以下 3 类中，较宽松的检验报告了更多显著处理对：

- CHYDR：Tukey 4 对，LSD 5 对，Duncan 5 对；
- NCOMP：Tukey 3 对，LSD 4 对，Duncan 4 对；
- PEPTI：Tukey 3 对，LSD 5 对，Duncan 5 对。

这说明小样本条件下，多重比较方法会影响部分显著性结论，需要在结果解释中明确。

### 5. 热稳定性限定核对

Figure 4/5 没有进行数字化。项目只记录原文明确报告的稳定组分强度：

```text
CHA = 17.67 × 10^6 counts mg^-1
CMA = 8.82 × 10^6 counts mg^-1
SA  = 6.56 × 10^6 counts mg^-1
```

并保留原文关于热稳定组分排序和高温柔性组分比例的定性结论。Figure 5 在本课程范围内不做曲线或数值数字化。

## 五、主要输出

- `index.html`：GitHub Pages 成果首页
- `reports/reproduction_report.md`：完整复现报告
- `docs/data_dictionary_zh.csv`：中文数据字典
- `results/table02_reproduction.png`：Table 2 复现图
- `results/figure02_reproduction.png`：Figure 2 复现图
- `results/sensitivity_summary.png`：显著性敏感性分析图
- `results/reproduction_status_matrix.png`：原文—Tukey 对比矩阵
- `results/statistical_results.csv`：完整统计结果
- `results/reproduction_comparison.csv`：原文对比结果
- `skills/paper-reproduce/SKILL.md`：课程自定义 Skill

## 六、学术诚信说明

> 本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。

本项目复现了论文数据处理、模拟分析、统计比较和图表表达流程，但没有获得作者原始重复观测值，不能将模拟分析结果表述为对作者原始数据的重新统计分析。
