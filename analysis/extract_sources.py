from __future__ import annotations

import csv
import hashlib
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DOCS = ROOT / "docs"
RAW.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)
PAPER_PDF = ROOT / "paper" / "magid-2025.pdf"

PAPER_ID = "MAGID_2025_STILL_106661"
DOI = "10.1016/j.still.2025.106661"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


metadata_fields = [
    "paper_id",
    "doi",
    "title",
    "authors",
    "journal",
    "year",
    "volume",
    "article_number",
    "study_site",
    "study_design",
    "n_plot",
    "treatments",
    "core_reproduction_scope",
    "secondary_check_scope",
    "random_seed",
    "n_sim",
    "license",
    "source_pdf_file",
    "source_pdf_sha256",
    "notes",
]

metadata_rows = [
    {
        "paper_id": PAPER_ID,
        "doi": DOI,
        "title": (
            "The effect of long-term, extremely high organic fertilization on "
            "the composition of soil organic matter"
        ),
        "authors": (
            "Jakob Magid; Gerald Jandl; Dorette Sophie Müller-Stöver; "
            "Peter Karl Leinweber"
        ),
        "journal": "Soil & Tillage Research",
        "year": "2025",
        "volume": "253",
        "article_number": "106661",
        "study_site": (
            "CRUCIAL long-term field experiment, University of Copenhagen "
            "experimental farm, Denmark"
        ),
        "study_design": "randomized_block",
        "n_plot": "3",
        "treatments": "NPK;SA;CMA;CHA",
        "core_reproduction_scope": "Table 2;Figure 2",
        "secondary_check_scope": (
            "Figure 4;Figure 5 thermal-stability values and qualitative statements only"
        ),
        "random_seed": "106661",
        "n_sim": "3",
        "license": "CC BY 4.0",
        "source_pdf_file": "paper/magid-2025.pdf",
        "source_pdf_sha256": sha256(PAPER_PDF),
        "notes": (
            "Raw observations and instrument-level spectra were not published. "
            "Table 2 supplies treatment-level means and standard deviations; "
            "Figure 2 spectra are extracted from vector lines in the open-access PDF."
        ),
    }
]

paper_metadata_path = RAW / "paper_metadata.csv"
write_csv(paper_metadata_path, metadata_fields, metadata_rows)


compound_names = {
    "CHYDR": ("carbohydrates", "碳水化合物"),
    "PHLM": ("phenols_and_lignin_monomers", "酚类和木质素单体"),
    "LDIM": ("lignin_dimers", "木质素二聚体"),
    "LIPID": ("lipids", "脂类"),
    "ALKY": ("alkylaromatics", "烷基芳香化合物"),
    "NCOMP": ("nitrogen_containing_compounds", "含氮化合物"),
    "PEPTI": ("peptides_and_amides", "肽类和非芳香酰胺"),
    "SUBER": ("suberin", "木栓质"),
    "FATTY": ("free_fatty_acids", "游离脂肪酸"),
}

# Values are transcribed directly from Table 2 of Magid et al. (2025).
# Table 2 reports mean (SD); n = 3. CHA has no superscript letters in the
# published table, therefore its significance_group is recorded as NA.
table02_values = {
    "NPK": {
        "CHYDR": (8.5, 1.4, "a"),
        "PHLM": (15.8, 0.8, "a"),
        "LDIM": (3.5, 0.4, "b"),
        "LIPID": (7.6, 0.6, "a"),
        "ALKY": (16.3, 0.6, "a"),
        "NCOMP": (3.8, 0.6, "a"),
        "PEPTI": (6.5, 0.9, "a"),
        "SUBER": (0.1, 0.0, "b"),
        "FATTY": (0.6, 0.1, "b"),
    },
    "SA": {
        "CHYDR": (5.7, 0.3, "a"),
        "PHLM": (12.4, 0.5, "b"),
        "LDIM": (4.5, 0.3, "a"),
        "LIPID": (8.9, 0.3, "a"),
        "ALKY": (15.4, 0.5, "a"),
        "NCOMP": (2.5, 0.1, "a"),
        "PEPTI": (4.8, 0.4, "a"),
        "SUBER": (0.3, 0.1, "a"),
        "FATTY": (1.2, 0.2, "a"),
    },
    "CMA": {
        "CHYDR": (6.1, 0.9, "a"),
        "PHLM": (14.1, 0.4, "a"),
        "LDIM": (4.4, 0.1, "a"),
        "LIPID": (8.3, 0.4, "a"),
        "ALKY": (15.5, 0.7, "b"),
        "NCOMP": (2.6, 0.6, "a"),
        "PEPTI": (5.1, 0.4, "a"),
        "SUBER": (0.2, 0.0, "b"),
        "FATTY": (1.1, 0.2, "b"),
    },
    "CHA": {
        "CHYDR": (3.6, 0.2, "NA"),
        "PHLM": (11.5, 0.2, "NA"),
        "LDIM": (4.4, 0.2, "NA"),
        "LIPID": (9.4, 0.1, "NA"),
        "ALKY": (13.5, 0.7, "NA"),
        "NCOMP": (1.7, 0.1, "NA"),
        "PEPTI": (3.6, 0.2, "NA"),
        "SUBER": (0.5, 0.1, "NA"),
        "FATTY": (2.5, 0.2, "NA"),
    },
}

table02_fields = [
    "extract_id",
    "paper_id",
    "doi",
    "source_type",
    "source_locator",
    "treatment_code",
    "compound_class_code",
    "compound_class_name_en",
    "compound_class_name_zh",
    "unit",
    "mean_value",
    "sd_value",
    "n_reported",
    "significance_group",
    "is_synthetic",
    "notes",
]

table02_rows = []
row_number = 0
for treatment in ["NPK", "SA", "CMA", "CHA"]:
    for compound_code, (mean, sd, letters) in table02_values[treatment].items():
        row_number += 1
        name_en, name_zh = compound_names[compound_code]
        notes = "Transcribed from Table 2; mean (SD)."
        if letters == "NA":
            notes += " No superscript letter is printed for CHA in the source table."
        table02_rows.append(
            {
                "extract_id": f"T02_{row_number:03d}",
                "paper_id": PAPER_ID,
                "doi": DOI,
                "source_type": "reported_table",
                "source_locator": "Table 2",
                "treatment_code": treatment,
                "compound_class_code": compound_code,
                "compound_class_name_en": name_en,
                "compound_class_name_zh": name_zh,
                "unit": "percent_tii",
                "mean_value": f"{mean:.1f}",
                "sd_value": f"{sd:.1f}",
                "n_reported": "3",
                "significance_group": letters,
                "is_synthetic": "false",
                "notes": notes,
            }
        )

table02_path = RAW / "table02_pyfims_compound_classes.csv"
write_csv(table02_path, table02_fields, table02_rows)


def extract_figure2_lines(
    page,
    *,
    treatment_code: str,
    bottom: float,
    top: float,
    x_axis: float,
    x_max: float,
) -> list[dict]:
    candidates = []
    for drawing in page.get_drawings():
        rect = drawing["rect"]
        if (
            rect.width < 1.2
            and rect.height > 0.2
            and abs(rect.y1 - bottom) < 0.7
            and rect.y0 >= top - 1.0
            and rect.x0 > x_axis + 0.5
            and rect.x1 <= x_max + 0.2
        ):
            candidates.append(rect)

    candidates.sort(key=lambda rect: (rect.x0 + rect.x1) / 2)
    if len(candidates) != 886:
        raise RuntimeError(
            f"Expected 886 vector peaks for {treatment_code}, got {len(candidates)}"
        )

    rows = []
    for m_z, rect in zip(range(15, 901), candidates):
        relative_intensity = (bottom - rect.y0) / (bottom - top) * 1.4
        rows.append(
            {
                "treatment_code": treatment_code,
                "m_z": m_z,
                "ion_intensity": f"{relative_intensity:.6f}",
            }
        )
    return rows


document = fitz.open(PAPER_PDF)
page = document[5]
curve_payload = []
curve_payload.extend(
    extract_figure2_lines(
        page,
        treatment_code="NPK",
        bottom=477.72,
        top=347.87,
        x_axis=80.34,
        x_max=278.75,
    )
)
curve_payload.extend(
    extract_figure2_lines(
        page,
        treatment_code="CHA",
        bottom=684.65,
        top=554.84,
        x_axis=79.70,
        x_max=278.10,
    )
)

curve_fields = [
    "extract_id",
    "paper_id",
    "doi",
    "figure_id",
    "panel_id",
    "treatment_code",
    "source_image_file",
    "source_image_sha256",
    "curve_role",
    "m_z",
    "ion_intensity",
    "digitization_method",
    "digitization_uncertainty",
    "is_synthetic",
    "notes",
]

curve_rows = []
for index, payload in enumerate(curve_payload, start=1):
    treatment = payload["treatment_code"]
    curve_rows.append(
        {
            "extract_id": f"F02C_{index:04d}",
            "paper_id": PAPER_ID,
            "doi": DOI,
            "figure_id": "Figure 2",
            "panel_id": "a" if treatment == "NPK" else "b",
            "treatment_code": treatment,
            "source_image_file": "paper/magid-2025.pdf",
            "source_image_sha256": sha256(PAPER_PDF),
            "curve_role": "mass_spectrum_relative_intensity",
            "m_z": payload["m_z"],
            "ion_intensity": payload["ion_intensity"],
            "digitization_method": "pdf_vector_line_extraction",
            "digitization_uncertainty": "0.01",
            "is_synthetic": "false",
            "notes": (
                "Relative intensity in percent of total ion intensity; "
                "converted from the vector peak lines in Figure 2."
            ),
        }
    )

curves_path = RAW / "figure02_mass_spectra_curves.csv"
write_csv(curves_path, curve_fields, curve_rows)

curve_lookup = {
    (row["treatment_code"], int(row["m_z"])): float(row["ion_intensity"])
    for row in curve_rows
}

peak_annotations = {
    60: ("CHYDR", "carbohydrate_marker"),
    84: ("CHYDR", "carbohydrate_marker"),
    96: ("CHYDR", "carbohydrate_marker"),
    110: ("CHYDR", "carbohydrate_marker"),
    126: ("CHYDR", "carbohydrate_marker"),
    178: ("PHLM", "lignin_building_block"),
    194: ("PHLM", "lignin_building_block"),
    208: ("PHLM", "lignin_building_block"),
    222: ("PHLM", "lignin_building_block"),
    234: ("PHLM", "lignin_building_block"),
    256: ("LIPID", "lipid_marker"),
    278: ("LIPID", "lipid_marker"),
    294: ("LIPID", "lipid_marker"),
    308: ("LIPID", "lipid_marker"),
    394: ("LIPID", "lipid_marker"),
    408: ("LIPID", "lipid_marker"),
}

peak_fields = [
    "extract_id",
    "paper_id",
    "doi",
    "figure_id",
    "panel_id",
    "treatment_code",
    "peak_label",
    "m_z",
    "compound_class_code",
    "source_mean",
    "source_sd",
    "n_reported",
    "peak_selection_rule",
    "digitization_method",
    "digitization_uncertainty",
    "significance_group",
    "is_synthetic",
    "notes",
]

peak_rows = []
peak_index = 0
for treatment, panel in [("NPK", "a"), ("CHA", "b")]:
    for m_z, (compound_class, role) in peak_annotations.items():
        peak_index += 1
        peak_rows.append(
            {
                "extract_id": f"F02P_{peak_index:03d}",
                "paper_id": PAPER_ID,
                "doi": DOI,
                "figure_id": "Figure 2",
                "panel_id": panel,
                "treatment_code": treatment,
                "peak_label": role,
                "m_z": m_z,
                "compound_class_code": compound_class,
                "source_mean": f"{curve_lookup[(treatment, m_z)]:.3f}",
                "source_sd": "NA",
                "n_reported": "3",
                "peak_selection_rule": (
                    "Marker peaks explicitly listed in the article text for Figure 2"
                ),
                "digitization_method": "pdf_vector_line_extraction",
                "digitization_uncertainty": "0.01",
                "significance_group": "NA",
                "is_synthetic": "false",
                "notes": (
                    "Digitized relative peak intensity in % of total ion intensity; "
                    "no standard deviation is shown for individual peaks in Figure 2."
                ),
            }
        )

peaks_path = RAW / "figure02_peak_intensities.csv"
write_csv(peaks_path, peak_fields, peak_rows)


ts_fields = [
    "extract_id",
    "paper_id",
    "doi",
    "figure_id",
    "panel_id",
    "treatment_code",
    "sample_scope",
    "thermostability_metric",
    "reported_value",
    "unit",
    "qualitative_result",
    "significance_group",
    "source_locator",
    "is_synthetic",
    "notes",
]

ts_rows = [
    {
        "extract_id": "TS_001",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4b",
        "treatment_code": "NA",
        "sample_scope": "bulk",
        "thermostability_metric": "overall_thermostability",
        "reported_value": "NA",
        "unit": "NA",
        "qualitative_result": (
            "Calculated thermostabilities differed between NPK and CHA and were "
            "almost the same for CMA and SA."
        ),
        "significance_group": "NA",
        "source_locator": "Section 3.4; Figure 4b",
        "is_synthetic": "false",
        "notes": "No exact treatment means are printed for overall thermostability.",
    },
    {
        "extract_id": "TS_002",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4b",
        "treatment_code": "CHA",
        "sample_scope": "bulk",
        "thermostability_metric": "stable_ion_intensity_per_sample_mass",
        "reported_value": "17.67",
        "unit": "1e6_counts_mg-1",
        "qualitative_result": "Highest stable-compound intensity per sample mass.",
        "significance_group": "NA",
        "source_locator": "Section 4",
        "is_synthetic": "false",
        "notes": "Reported in the text, not digitized from Figure 4 or Figure 5.",
    },
    {
        "extract_id": "TS_003",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4b",
        "treatment_code": "CMA",
        "sample_scope": "bulk",
        "thermostability_metric": "stable_ion_intensity_per_sample_mass",
        "reported_value": "8.82",
        "unit": "1e6_counts_mg-1",
        "qualitative_result": "Intermediate stable-compound intensity per sample mass.",
        "significance_group": "NA",
        "source_locator": "Section 4",
        "is_synthetic": "false",
        "notes": "Reported in the text, not digitized from Figure 4 or Figure 5.",
    },
    {
        "extract_id": "TS_004",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4b",
        "treatment_code": "SA",
        "sample_scope": "bulk",
        "thermostability_metric": "stable_ion_intensity_per_sample_mass",
        "reported_value": "6.56",
        "unit": "1e6_counts_mg-1",
        "qualitative_result": "Lowest reported stable-compound intensity per sample mass.",
        "significance_group": "NA",
        "source_locator": "Section 4",
        "is_synthetic": "false",
        "notes": "Reported in the text, not digitized from Figure 4 or Figure 5.",
    },
    {
        "extract_id": "TS_005",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4",
        "treatment_code": "NA",
        "sample_scope": "thermally_stable_compound_classes",
        "thermostability_metric": "thermostability_rank",
        "reported_value": "NA",
        "unit": "NA",
        "qualitative_result": (
            "Thermostability of lignin dimers, lipids and alkylaromatics followed SA, "
            "CMA > CHA; the overall ion thermostability had the same order."
        ),
        "significance_group": "NA",
        "source_locator": "Section 4; Figure 4b",
        "is_synthetic": "false",
        "notes": "Qualitative ordering reported in the article.",
    },
    {
        "extract_id": "TS_006",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 4",
        "panel_id": "4",
        "treatment_code": "NA",
        "sample_scope": "otherwise_labile_compound_classes",
        "thermostability_metric": "high_temperature_stable_proportion",
        "reported_value": "NA",
        "unit": "NA",
        "qualitative_result": (
            "Proportions released at >410 C for otherwise mostly labile compounds "
            "followed NPK > CMA ~ SA > CHA."
        ),
        "significance_group": "NA",
        "source_locator": "Section 3.4; Section 4; Figure 4",
        "is_synthetic": "false",
        "notes": "Numerical curve values were not digitized under project scope.",
    },
    {
        "extract_id": "TS_007",
        "paper_id": PAPER_ID,
        "doi": DOI,
        "figure_id": "Figure 5",
        "panel_id": "NA",
        "treatment_code": "NA",
        "sample_scope": "NA",
        "thermostability_metric": "not_in_core_scope",
        "reported_value": "NA",
        "unit": "NA",
        "qualitative_result": (
            "Figure 5 is not digitized or numerically reconstructed under the "
            "D2RS project scope."
        ),
        "significance_group": "NA",
        "source_locator": "Project scope decision",
        "is_synthetic": "false",
        "notes": (
            "The published Figure 5 concerns POM composition; only the project's "
            "limited qualitative check is recorded, with no digitization."
        ),
    },
]

ts_path = RAW / "figure04_figure05_thermostability_check.csv"
write_csv(ts_path, ts_fields, ts_rows)


dictionary_specs = {
    "paper_metadata.csv": metadata_fields,
    "table02_pyfims_compound_classes.csv": table02_fields,
    "figure02_mass_spectra_curves.csv": curve_fields,
    "figure02_peak_intensities.csv": peak_fields,
    "figure04_figure05_thermostability_check.csv": ts_fields,
    "replicated_samples.csv": [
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
    ],
    "statistical_results.csv": [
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
    ],
    "reproduction_comparison.csv": [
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
    ],
}

field_descriptions = {
    "extract_id": ("提取记录编号", "文本，主键", "", "NA", "F02C_0001"),
    "paper_id": ("论文编号", "文本，外键", "", "NA", PAPER_ID),
    "doi": ("文献 DOI", "文本", "", "NA", DOI),
    "source_type": ("来源类型", "分类文本", "", "NA", "reported_table"),
    "source_locator": ("原文位置", "文本", "", "NA", "Table 2"),
    "treatment_code": ("处理代码", "分类文本", "NPK;SA;CMA;CHA", "NA", "NPK"),
    "compound_class_code": ("Py-FIMS 化合物类别代码", "分类文本", "CHYDR;PHLM;LDIM;LIPID;ALKY;NCOMP;PEPTI;SUBER;FATTY", "NA", "CHYDR"),
    "compound_class_name_en": ("化合物类别英文名", "文本", "", "NA", "carbohydrates"),
    "compound_class_name_zh": ("化合物类别中文名", "文本", "", "NA", "碳水化合物"),
    "unit": ("单位", "文本", "", "NA", "percent_tii"),
    "mean_value": ("原文报告均值", "数值", "", "NA，不填 0", "8.5"),
    "sd_value": ("原文报告标准差", "数值", "", "NA，不填 0", "1.4"),
    "n_reported": ("原文报告重复数", "整数", "", "NA", "3"),
    "significance_group": ("原文上标显著性字母", "文本", "", "NA", "a"),
    "is_synthetic": ("是否为模拟数据", "布尔文本", "true;false", "NA", "false"),
    "notes": ("备注", "文本", "", "NA", "示例说明"),
    "figure_id": ("原文图号", "文本", "", "NA", "Figure 2"),
    "panel_id": ("原文分面编号", "文本", "", "NA", "a"),
    "source_image_file": ("来源 PDF/图像文件", "相对路径文本", "", "NA", "paper/magid-2025.pdf"),
    "source_image_sha256": ("来源文件 SHA-256", "文本", "", "NA", "64位十六进制"),
    "curve_role": ("曲线角色", "分类文本", "", "NA", "mass_spectrum_relative_intensity"),
    "m_z": ("质荷比", "数值", "", "NA", "96"),
    "ion_intensity": ("相对离子强度", "数值", "%TII", "NA", "0.913000"),
    "digitization_method": ("数字化方法", "分类文本", "", "NA", "pdf_vector_line_extraction"),
    "digitization_uncertainty": ("数字化不确定度", "数值", "%TII", "NA", "0.01"),
    "peak_label": ("峰标签", "文本", "", "NA", "carbohydrate_marker"),
    "source_mean": ("数字化或原文峰强度均值", "数值", "%TII", "NA", "1.230"),
    "source_sd": ("峰强度标准差", "数值", "%TII", "NA；图 2 未给出", "NA"),
    "peak_selection_rule": ("特征峰选择规则", "文本", "", "NA", "原文明确列出的标志峰"),
    "sample_scope": ("样品/组分范围", "文本", "", "NA", "bulk"),
    "thermostability_metric": ("热稳定性指标", "文本", "", "NA", "overall_thermostability"),
    "reported_value": ("原文报告数值", "数值", "", "NA", "17.67"),
    "qualitative_result": ("定性结果", "文本", "", "NA", "热稳定性排序或结论"),
    "title": ("论文题目", "文本", "", "NA", "论文题名"),
    "authors": ("作者", "文本", "", "NA", "Magid 等"),
    "journal": ("期刊", "文本", "", "NA", "Soil & Tillage Research"),
    "year": ("年份", "整数", "", "NA", "2025"),
    "volume": ("卷", "文本", "", "NA", "253"),
    "article_number": ("文章号", "文本", "", "NA", "106661"),
    "study_site": ("试验地点", "文本", "", "NA", "CRUCIAL"),
    "study_design": ("试验设计", "分类文本", "", "NA", "randomized_block"),
    "n_plot": ("田间重复数", "整数", "", "NA", "3"),
    "treatments": ("处理集合", "文本", "", "NA", "NPK;SA;CMA;CHA"),
    "core_reproduction_scope": ("核心复现范围", "文本", "", "NA", "Table 2;Figure 2"),
    "secondary_check_scope": ("限定核对范围", "文本", "", "NA", "Figure 4;Figure 5"),
    "random_seed": ("模拟随机种子", "整数", "", "NA", "106661"),
    "n_sim": ("模拟重复数", "整数", "", "NA", "3"),
    "license": ("许可协议", "文本", "", "NA", "CC BY 4.0"),
    "source_pdf_file": ("来源论文 PDF", "相对路径", "", "NA", "paper/magid-2025.pdf"),
    "sim_id": ("模拟记录编号", "文本，主键", "", "NA", "SIM_T02_001_1"),
    "source_extract_id": ("来源提取记录编号", "文本，外键", "", "NA", "T02_001"),
    "simulation_index": ("模拟重复序号", "整数", "1;2;3", "NA", "1"),
    "z_value": ("构造公式中的 z 值", "数值", "-1;0;1", "NA", "-1"),
    "dataset_scope": ("数据范围", "分类文本", "", "NA", "pyfims_compound_pct_tii"),
    "variable_code": ("变量代码", "分类文本", "", "NA", "CHYDR"),
    "variable_name_en": ("变量英文名", "文本", "", "NA", "carbohydrates"),
    "variable_name_zh": ("变量中文名", "文本", "", "NA", "碳水化合物"),
    "simulated_value": ("模拟观测值", "数值", "", "NA；不可估计时", "7.1"),
    "simulation_formula": ("模拟公式", "文本", "", "NA", "mean_plus_z_times_sd"),
    "simulation_status": ("模拟状态", "分类文本", "simulated;not_estimable", "NA", "simulated"),
    "analysis_id": ("统计分析记录编号", "文本，主键", "", "NA", "STAT_0001"),
    "treatment_1": ("成对比较处理 1", "分类文本", "NPK;SA;CMA;CHA", "NA", "NPK"),
    "treatment_2": ("成对比较处理 2", "分类文本", "NPK;SA;CMA;CHA", "NA", "SA"),
    "n_per_group": ("各处理模拟样本数", "文本", "", "NA", "NPK:3;SA:3;CMA:3;CHA:3"),
    "levene_statistic": ("Levene 检验统计量", "数值", "", "NA", "0.52"),
    "levene_p_value": ("Levene 检验 p 值", "数值", "", "NA", "0.68"),
    "anova_f": ("单因素 ANOVA F 值", "数值", "", "NA", "12.4"),
    "anova_p_value": ("单因素 ANOVA p 值", "数值", "", "NA", "0.0022"),
    "tukey_mean_difference": ("Tukey 均值差", "数值", "", "NA", "-2.8"),
    "tukey_p_value": ("Tukey HSD p 值", "数值", "", "NA", "0.021"),
    "tukey_significant": ("Tukey 是否显著", "布尔文本", "true;false", "NA", "true"),
    "lsd_p_value": ("LSD p 值", "数值", "", "NA", "0.011"),
    "lsd_significant": ("LSD 是否显著", "布尔文本", "true;false", "NA", "true"),
    "duncan_p_value": ("Duncan p 值", "数值", "", "NA", "0.015"),
    "duncan_significant": ("Duncan 是否显著", "布尔文本", "true;false", "NA", "true"),
    "analysis_status": ("分析状态", "分类文本", "complete;not_estimable", "NA", "complete"),
    "comparison_id": ("复现对比编号", "文本，主键", "", "NA", "CMP_0001"),
    "paper_group_1": ("处理 1 的原文显著性字母", "文本", "", "NA", "a"),
    "paper_group_2": ("处理 2 的原文显著性字母", "文本", "", "NA", "b"),
    "paper_significant": ("原文两处理是否显著", "布尔文本", "true;false", "NA", "true"),
    "tukey_comparison_status": ("Tukey 对比原文状态", "分类文本", "consistent;inconsistent;not_verifiable", "NA", "consistent"),
    "sensitivity_note": ("敏感性分析说明", "文本", "", "NA", "LSD/Duncan 不替代 Tukey HSD"),
}

dictionary_rows = []
for table_name, columns in dictionary_specs.items():
    for column in columns:
        chinese, dtype, allowed, missing, example = field_descriptions.get(
            column,
            ("待补充", "文本", "", "NA", ""),
        )
        dictionary_rows.append(
            {
                "table_name": table_name,
                "column_name": column,
                "chinese_name": chinese,
                "definition": chinese,
                "data_type": dtype,
                "allowed_values": allowed,
                "unit": "%TII" if column in {"ion_intensity", "source_mean", "source_sd"} else "NA",
                "missing_value_rule": missing,
                "is_primary_or_foreign_key": (
                    "primary_key"
                    if column == "extract_id"
                    else "foreign_key"
                    if column in {"paper_id", "source_extract_id"}
                    else "none"
                ),
                "example": example,
                "notes": "布尔值仅允许小写 true 或 false；缺失值统一写 NA。",
            }
        )

dictionary_path = DOCS / "data_dictionary_zh.csv"
write_csv(
    dictionary_path,
    [
        "table_name",
        "column_name",
        "chinese_name",
        "definition",
        "data_type",
        "allowed_values",
        "unit",
        "missing_value_rule",
        "is_primary_or_foreign_key",
        "example",
        "notes",
    ],
    dictionary_rows,
)

print(f"Wrote {paper_metadata_path}")
print(f"Wrote {table02_path} ({len(table02_rows)} rows)")
print(f"Wrote {curves_path} ({len(curve_rows)} rows)")
print(f"Wrote {peaks_path} ({len(peak_rows)} rows)")
print(f"Wrote {ts_path} ({len(ts_rows)} rows)")
print(f"Wrote {dictionary_path} ({len(dictionary_rows)} rows)")
