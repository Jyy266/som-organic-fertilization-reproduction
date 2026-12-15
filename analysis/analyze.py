from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scikit_posthocs as sp
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd


plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SYNTHETIC = ROOT / "data" / "synthetic"
RESULTS = ROOT / "results"
REPORTS = ROOT / "reports"
for directory in [SYNTHETIC, RESULTS, REPORTS]:
    directory.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 106661
N_SIM = 3
Z_VALUES = np.array([-1.0, 0.0, 1.0])
TREATMENTS = ["NPK", "SA", "CMA", "CHA"]
DISCLAIMER = (
    "本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，"
    "仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。"
)


def read_raw(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False, dtype=str)
    # The project convention is NA only.
    return frame.fillna("NA")


def validate_raw(frame: pd.DataFrame, name: str) -> None:
    if "is_synthetic" in frame:
        invalid = set(frame["is_synthetic"]) - {"true", "false"}
        if invalid:
            raise ValueError(f"{name}: invalid is_synthetic values: {sorted(invalid)}")
        if "false" not in set(frame["is_synthetic"]):
            raise ValueError(f"{name}: raw extraction must contain is_synthetic=false")
    if "treatment_code" in frame:
        invalid = set(frame["treatment_code"]) - set(TREATMENTS + ["NA"])
        if invalid:
            raise ValueError(f"{name}: invalid treatment codes: {sorted(invalid)}")


table02 = read_raw(RAW / "table02_pyfims_compound_classes.csv")
curves = read_raw(RAW / "figure02_mass_spectra_curves.csv")
peaks = read_raw(RAW / "figure02_peak_intensities.csv")
thermostability = read_raw(RAW / "figure04_figure05_thermostability_check.csv")

for dataframe, name in [
    (table02, "table02"),
    (curves, "figure02_curves"),
    (peaks, "figure02_peaks"),
    (thermostability, "thermostability_check"),
]:
    validate_raw(dataframe, name)


def numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.replace("NA", np.nan), errors="coerce")


def format_number(value: float) -> str:
    if pd.isna(value):
        return "NA"
    return f"{float(value):.10g}"


sim_rows: list[dict] = []


def add_simulated_source(
    *,
    source_id: str,
    dataset_scope: str,
    source_type: str,
    treatment: str,
    variable_code: str,
    variable_name_en: str,
    variable_name_zh: str,
    unit: str,
    source_mean: float,
    source_sd: float,
    rng: np.random.Generator,
) -> None:
    eligible = not pd.isna(source_mean) and not pd.isna(source_sd)
    z_order = rng.permutation(Z_VALUES)
    for simulation_index, z_value in enumerate(z_order, start=1):
        simulated_value = (
            source_mean + z_value * source_sd if eligible else np.nan
        )
        sim_rows.append(
            {
                "sim_id": f"SIM_{source_id}_{simulation_index}",
                "source_extract_id": source_id,
                "paper_id": "MAGID_2025_STILL_106661",
                "random_seed": RANDOM_SEED,
                "n_sim": N_SIM,
                "simulation_index": simulation_index,
                "z_value": format_number(z_value),
                "dataset_scope": dataset_scope,
                "source_type": source_type,
                "treatment_code": treatment,
                "variable_code": variable_code,
                "variable_name_en": variable_name_en,
                "variable_name_zh": variable_name_zh,
                "unit": unit,
                "source_mean": format_number(source_mean),
                "source_sd": format_number(source_sd),
                "simulated_value": format_number(simulated_value),
                "simulation_formula": "mean_plus_z_times_sd",
                "simulation_status": "simulated" if eligible else "not_estimable",
                "is_synthetic": "true",
                "notes": DISCLAIMER,
            }
        )


rng = np.random.default_rng(RANDOM_SEED)

# Core Table 2 simulation: every treatment x compound class creates 3 rows.
for _, row in table02.sort_values(["compound_class_code", "treatment_code"]).iterrows():
    add_simulated_source(
        source_id=row["extract_id"],
        dataset_scope="pyfims_compound_pct_tii",
        source_type=row["source_type"],
        treatment=row["treatment_code"],
        variable_code=row["compound_class_code"],
        variable_name_en=row["compound_class_name_en"],
        variable_name_zh=row["compound_class_name_zh"],
        unit=row["unit"],
        source_mean=float(row["mean_value"]),
        source_sd=float(row["sd_value"]),
        rng=rng,
    )

# Figure 2 peak intensities are digitized means only; SD is NA in the source.
# Audit rows are retained so missing uncertainty is explicit and never turned into 0.
for _, row in peaks.sort_values(["m_z", "treatment_code"]).iterrows():
    add_simulated_source(
        source_id=row["extract_id"],
        dataset_scope="pyfims_peak_intensity",
        source_type="digitized_figure",
        treatment=row["treatment_code"],
        variable_code=f"mz_{int(float(row['m_z'])):03d}",
        variable_name_en=row["peak_label"],
        variable_name_zh=f"m/z {int(float(row['m_z']))} 特征峰",
        unit="percent_tii",
        source_mean=float(row["source_mean"]),
        source_sd=np.nan,
        rng=rng,
    )

sim_fields = [
    "sim_id",
    "source_extract_id",
    "paper_id",
    "random_seed",
    "n_sim",
    "simulation_index",
    "z_value",
    "dataset_scope",
    "source_type",
    "treatment_code",
    "variable_code",
    "variable_name_en",
    "variable_name_zh",
    "unit",
    "source_mean",
    "source_sd",
    "simulated_value",
    "simulation_formula",
    "simulation_status",
    "is_synthetic",
    "notes",
]
sim_df = pd.DataFrame(sim_rows, columns=sim_fields)
sim_path = SYNTHETIC / "replicated_samples.csv"
sim_df.to_csv(sim_path, index=False, encoding="utf-8-sig")


def pairwise_tukey_table(group_frame: pd.DataFrame) -> dict[tuple[str, str], float]:
    result = pairwise_tukeyhsd(
        endog=group_frame["value"].to_numpy(dtype=float),
        groups=group_frame["treatment_code"].to_numpy(),
        alpha=0.05,
    )
    output = {}
    rows = result._results_table.data[1:]
    for group1, group2, _mean_diff, p_value, _lower, _upper, _reject in rows:
        output[tuple(sorted([str(group1), str(group2)]))] = float(p_value)
    return output


def lsd_table(group_frame: pd.DataFrame) -> dict[tuple[str, str], float]:
    groups = {
        treatment: frame["value"].to_numpy(dtype=float)
        for treatment, frame in group_frame.groupby("treatment_code")
    }
    all_values = group_frame["value"].to_numpy(dtype=float)
    grand_mean = np.mean(all_values)
    sse = sum(np.sum((values - np.mean(values)) ** 2) for values in groups.values())
    df_error = len(all_values) - len(groups)
    mse = sse / df_error
    output = {}
    treatments = sorted(groups)
    for index, first in enumerate(treatments):
        for second in treatments[index + 1 :]:
            difference = abs(np.mean(groups[first]) - np.mean(groups[second]))
            se = math.sqrt(mse * (1 / len(groups[first]) + 1 / len(groups[second])))
            t_value = difference / se if se > 0 else math.inf if difference > 0 else 0.0
            p_value = 2 * stats.t.sf(abs(t_value), df_error)
            output[(first, second)] = float(p_value)
    return output


def duncan_table(group_frame: pd.DataFrame) -> dict[tuple[str, str], float]:
    result = sp.posthoc_duncan(
        group_frame,
        val_col="value",
        group_col="treatment_code",
    )
    output = {}
    treatments = sorted(result.index)
    for index, first in enumerate(treatments):
        for second in treatments[index + 1 :]:
            output[tuple(sorted([first, second]))] = float(result.loc[first, second])
    return output


stat_fields = [
    "analysis_id",
    "dataset_scope",
    "variable_code",
    "treatment_1",
    "treatment_2",
    "n_per_group",
    "levene_statistic",
    "levene_p_value",
    "anova_f",
    "anova_p_value",
    "tukey_mean_difference",
    "tukey_p_value",
    "tukey_significant",
    "lsd_p_value",
    "lsd_significant",
    "duncan_p_value",
    "duncan_significant",
    "analysis_status",
    "is_synthetic",
    "notes",
]

stat_rows: list[dict] = []
stat_counter = 0
working = sim_df[sim_df["simulation_status"] == "simulated"].copy()
working["value"] = numeric(working["simulated_value"])

for (scope, variable_code), variable_frame in working.groupby(
    ["dataset_scope", "variable_code"], sort=True
):
    group_sizes = variable_frame.groupby("treatment_code")["value"].count().to_dict()
    complete = all(group_sizes.get(treatment, 0) >= 2 for treatment in TREATMENTS)
    if not complete:
        stat_counter += 1
        stat_rows.append(
            {
                "analysis_id": f"STAT_{stat_counter:04d}",
                "dataset_scope": scope,
                "variable_code": variable_code,
                "treatment_1": "NA",
                "treatment_2": "NA",
                "n_per_group": ";".join(
                    f"{treatment}:{group_sizes.get(treatment, 0)}"
                    for treatment in TREATMENTS
                ),
                "levene_statistic": "NA",
                "levene_p_value": "NA",
                "anova_f": "NA",
                "anova_p_value": "NA",
                "tukey_mean_difference": "NA",
                "tukey_p_value": "NA",
                "tukey_significant": "NA",
                "lsd_p_value": "NA",
                "lsd_significant": "NA",
                "duncan_p_value": "NA",
                "duncan_significant": "NA",
                "analysis_status": "not_estimable",
                "is_synthetic": "true",
                "notes": "At least one treatment lacks n>=2 simulated observations.",
            }
        )
        continue

    groups = [
        variable_frame.loc[
            variable_frame["treatment_code"] == treatment, "value"
        ].to_numpy(dtype=float)
        for treatment in TREATMENTS
    ]
    levene_result = stats.levene(*groups, center="median")
    anova_result = stats.f_oneway(*groups)
    tukey = pairwise_tukey_table(variable_frame)
    lsd = lsd_table(variable_frame)
    duncan = duncan_table(variable_frame)
    means = {
        treatment: variable_frame.loc[
            variable_frame["treatment_code"] == treatment, "value"
        ].mean()
        for treatment in TREATMENTS
    }

    for index, first in enumerate(TREATMENTS):
        for second in TREATMENTS[index + 1 :]:
            key = tuple(sorted([first, second]))
            stat_counter += 1
            tukey_p = tukey[key]
            lsd_p = lsd[key]
            duncan_p = duncan[key]
            stat_rows.append(
                {
                    "analysis_id": f"STAT_{stat_counter:04d}",
                    "dataset_scope": scope,
                    "variable_code": variable_code,
                    "treatment_1": first,
                    "treatment_2": second,
                    "n_per_group": ";".join(
                        f"{treatment}:{group_sizes[treatment]}"
                        for treatment in TREATMENTS
                    ),
                    "levene_statistic": format_number(levene_result.statistic),
                    "levene_p_value": format_number(levene_result.pvalue),
                    "anova_f": format_number(anova_result.statistic),
                    "anova_p_value": format_number(anova_result.pvalue),
                    "tukey_mean_difference": format_number(means[second] - means[first]),
                    "tukey_p_value": format_number(tukey_p),
                    "tukey_significant": "true" if tukey_p < 0.05 else "false",
                    "lsd_p_value": format_number(lsd_p),
                    "lsd_significant": "true" if lsd_p < 0.05 else "false",
                    "duncan_p_value": format_number(duncan_p),
                    "duncan_significant": "true" if duncan_p < 0.05 else "false",
                    "analysis_status": "complete",
                    "is_synthetic": "true",
                    "notes": DISCLAIMER,
                }
            )

stats_df = pd.DataFrame(stat_rows, columns=stat_fields)
stats_path = RESULTS / "statistical_results.csv"
stats_df.to_csv(stats_path, index=False, encoding="utf-8-sig")


comparison_fields = [
    "comparison_id",
    "dataset_scope",
    "variable_code",
    "treatment_1",
    "treatment_2",
    "paper_group_1",
    "paper_group_2",
    "paper_significant",
    "tukey_p_value",
    "tukey_significant",
    "tukey_comparison_status",
    "lsd_significant",
    "duncan_significant",
    "sensitivity_note",
    "is_synthetic",
    "notes",
]

raw_t2 = table02.copy()
raw_t2["mean_numeric"] = numeric(raw_t2["mean_value"])
raw_t2["sd_numeric"] = numeric(raw_t2["sd_value"])
comparison_rows: list[dict] = []
comparison_counter = 0

for variable_code, original in raw_t2.groupby("compound_class_code", sort=True):
    original_by_treatment = {
        row["treatment_code"]: row for _, row in original.iterrows()
    }
    reproduced = stats_df[
        (stats_df["dataset_scope"] == "pyfims_compound_pct_tii")
        & (stats_df["variable_code"] == variable_code)
        & (stats_df["analysis_status"] == "complete")
    ]
    for _, stat_row in reproduced.iterrows():
        first = stat_row["treatment_1"]
        second = stat_row["treatment_2"]
        first_group = original_by_treatment[first]["significance_group"]
        second_group = original_by_treatment[second]["significance_group"]
        if first_group == "NA" or second_group == "NA":
            paper_significant = "NA"
            tukey_status = "not_verifiable"
        else:
            shared = bool(set(first_group) & set(second_group))
            paper_significant = "false" if shared else "true"
            tukey_status = (
                "consistent"
                if paper_significant == stat_row["tukey_significant"]
                else "inconsistent"
            )
        comparison_counter += 1
        comparison_rows.append(
            {
                "comparison_id": f"CMP_{comparison_counter:04d}",
                "dataset_scope": "pyfims_compound_pct_tii",
                "variable_code": variable_code,
                "treatment_1": first,
                "treatment_2": second,
                "paper_group_1": first_group,
                "paper_group_2": second_group,
                "paper_significant": paper_significant,
                "tukey_p_value": stat_row["tukey_p_value"],
                "tukey_significant": stat_row["tukey_significant"],
                "tukey_comparison_status": tukey_status,
                "lsd_significant": stat_row["lsd_significant"],
                "duncan_significant": stat_row["duncan_significant"],
                "sensitivity_note": (
                    "LSD and Duncan are sensitivity analyses and do not replace Tukey HSD."
                ),
                "is_synthetic": "true",
                "notes": DISCLAIMER,
            }
        )

comparison_df = pd.DataFrame(comparison_rows, columns=comparison_fields)
comparison_path = RESULTS / "reproduction_comparison.csv"
comparison_df.to_csv(comparison_path, index=False, encoding="utf-8-sig")


# Figure: Table 2 reproduction.
class_order = list(dict.fromkeys(table02["compound_class_code"]))
colors = {"NPK": "#287c7a", "SA": "#93c7c4", "CMA": "#f0cf7a", "CHA": "#b86714"}
fig, axes = plt.subplots(3, 3, figsize=(15, 11), constrained_layout=True)
for axis, compound_code in zip(axes.flat, class_order):
    subset = table02[table02["compound_class_code"] == compound_code].set_index(
        "treatment_code"
    ).loc[TREATMENTS]
    means = numeric(subset["mean_value"]).to_numpy()
    sds = numeric(subset["sd_value"]).to_numpy()
    x_positions = np.arange(len(TREATMENTS))
    axis.bar(
        x_positions,
        means,
        yerr=sds,
        capsize=4,
        color=[colors[treatment] for treatment in TREATMENTS],
        edgecolor="black",
        linewidth=0.5,
    )
    axis.set_xticks(x_positions, TREATMENTS)
    axis.set_title(f"{compound_code} — %TII")
    axis.set_ylabel("%TII")
    axis.spines[["top", "right"]].set_visible(False)
fig.suptitle(
    "Table 2 reproduction: mean ± SD reconstructed from reported values\n"
    "Bars show source means; error bars show source SDs.",
    fontsize=15,
)
fig.text(
    0.5,
    -0.015,
    DISCLAIMER,
    ha="center",
    va="top",
    fontsize=10,
    wrap=True,
)
table2_plot = RESULTS / "table02_reproduction.png"
fig.savefig(table2_plot, dpi=220, bbox_inches="tight")
plt.close(fig)


# Figure: Figure 2 Py-FIMS spectra reconstructed from PDF vector lines.
fig, axes = plt.subplots(2, 1, figsize=(12, 8), sharex=True, constrained_layout=True)
for axis, treatment, label in zip(axes, ["NPK", "CHA"], ["(a) NPK", "(b) CHA"]):
    subset = curves[curves["treatment_code"] == treatment].copy()
    m_z = numeric(subset["m_z"])
    intensity = numeric(subset["ion_intensity"])
    axis.vlines(m_z, 0, intensity, color="#444444", linewidth=0.45)
    axis.set_xlim(0, 900)
    axis.set_ylim(0, 1.4)
    axis.set_ylabel("Relative intensity (%TII)")
    axis.set_title(label)
    axis.spines[["top", "right"]].set_visible(False)
axes[-1].set_xlabel("m/z")
fig.suptitle(
    "Figure 2 reproduction: Py-FIMS mass spectra digitized from vector lines",
    fontsize=15,
)
fig.text(
    0.5,
    -0.01,
    DISCLAIMER,
    ha="center",
    va="top",
    fontsize=10,
    wrap=True,
)
figure2_plot = RESULTS / "figure02_reproduction.png"
fig.savefig(figure2_plot, dpi=220, bbox_inches="tight")
plt.close(fig)


# Sensitivity summary plot.
complete_stats = stats_df[stats_df["analysis_status"] == "complete"].copy()
sensitivity_rows = []
for variable_code, frame in complete_stats.groupby("variable_code", sort=True):
    sensitivity_rows.append(
        {
            "variable_code": variable_code,
            "tukey_significant_pairs": int((frame["tukey_significant"] == "true").sum()),
            "lsd_significant_pairs": int((frame["lsd_significant"] == "true").sum()),
            "duncan_significant_pairs": int((frame["duncan_significant"] == "true").sum()),
        }
    )
sensitivity_df = pd.DataFrame(sensitivity_rows)
sensitivity_path = RESULTS / "sensitivity_summary.csv"
sensitivity_df.to_csv(sensitivity_path, index=False, encoding="utf-8-sig")

fig, axis = plt.subplots(figsize=(12, 5), constrained_layout=True)
x = np.arange(len(sensitivity_df))
width = 0.25
axis.bar(x - width, sensitivity_df["tukey_significant_pairs"], width, label="Tukey HSD")
axis.bar(x, sensitivity_df["lsd_significant_pairs"], width, label="LSD")
axis.bar(x + width, sensitivity_df["duncan_significant_pairs"], width, label="Duncan")
axis.set_xticks(x, sensitivity_df["variable_code"])
axis.set_ylabel("Number of significant treatment pairs")
axis.set_title("Sensitivity of significance conclusions across 4 treatments")
axis.legend(frameon=False)
axis.spines[["top", "right"]].set_visible(False)
fig.text(
    0.5,
    -0.02,
    DISCLAIMER,
    ha="center",
    va="top",
    fontsize=10,
    wrap=True,
)
sensitivity_plot = RESULTS / "sensitivity_summary.png"
fig.savefig(sensitivity_plot, dpi=220, bbox_inches="tight")
plt.close(fig)


def markdown_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No rows_"
    headers = list(frame.columns)
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in frame.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in headers) + " |")
    return "\n".join(lines)


anova_summary = complete_stats.drop_duplicates("variable_code")[
    [
        "variable_code",
        "levene_statistic",
        "levene_p_value",
        "anova_f",
        "anova_p_value",
    ]
].copy()

status_counts = comparison_df["tukey_comparison_status"].value_counts().to_dict()
raw_curve_counts = curves["treatment_code"].value_counts().to_dict()

report = f"""# Magid et al. (2025) SOM 组成复现报告

> {DISCLAIMER}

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

Figure 2 包含 NPK 和 CHA 两个典型处理的全谱。项目从开放获取 PDF 的矢量峰线中提取每处理 886 个 `m/z=15–900` 的相对强度，共 `{sum(raw_curve_counts.values())}` 行曲线记录。Figure 2 没有给出单峰标准差，因此特征峰 `source_sd` 保持 `NA`，不进入四处理 ANOVA。

Figure 4 和 Figure 5 未进行数字化；只录入原文明确报告的热稳定性数值、排序与定性描述。

## 3. 原始提取表概况

- Table 2：`36` 条处理 × 化合物汇总记录。
- Figure 2 全谱曲线：`NPK={raw_curve_counts.get("NPK", 0)}`，`CHA={raw_curve_counts.get("CHA", 0)}`。
- Figure 2 标注特征峰：`{len(peaks)}` 条，`source_sd` 全部为 `NA`。
- 模拟重复表：`{len(sim_df)}` 行，其中 Table 2 可估计记录产生 `{int((sim_df["simulation_status"] == "simulated").sum())}` 行，Figure 2 峰强审计记录 `{int((sim_df["simulation_status"] == "not_estimable").sum())}` 行。

## 4. 统计方法

- Levene 方差齐性检验（中位数中心化）。
- 单因素方差分析。
- Tukey HSD 主多重比较。
- LSD、Duncan 作为敏感性分析，不替代 Tukey HSD。
- 以 `compound_class_code` 为独立分析单位，不跨化合物类别合并检验。
- `n_sim=3`，随机种子 `106661`。

## 5. ANOVA 与 Levene 结果

{markdown_table(anova_summary)}

## 6. 原文显著性字母与 Tukey HSD 对比

正文对比统计：`{status_counts}`。

完整逐对结果见 `results/reproduction_comparison.csv`。CHA 在原文 Table 2 中没有印出显著性字母，因此所有涉及 CHA 的原文显著性均记为 `NA`，比较状态记为 `not_verifiable`，不能反向推断。

## 7. 敏感性分析

{markdown_table(sensitivity_df)}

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
"""

report_path = REPORTS / "reproduction_report.md"
report_path.write_text(report, encoding="utf-8")

print(f"Wrote {sim_path}: {len(sim_df)} rows")
print(f"Wrote {stats_path}: {len(stats_df)} rows")
print(f"Wrote {comparison_path}: {len(comparison_df)} rows")
print(f"Wrote {sensitivity_path}: {len(sensitivity_df)} rows")
print(f"Wrote {report_path}")
print(f"Comparison status counts: {status_counts}")
