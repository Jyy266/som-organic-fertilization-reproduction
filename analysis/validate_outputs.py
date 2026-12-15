from __future__ import annotations

import csv
import math
import statistics
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DISCLAIMER = (
    "本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，"
    "仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。"
)
TREATMENTS = {"NPK", "SA", "CMA", "CHA"}

# Canonical transcription from the published Table 2: mean, SD, superscript.
EXPECTED_TABLE02 = {
    ("NPK", "CHYDR"): (8.5, 1.4, "a"),
    ("NPK", "PHLM"): (15.8, 0.8, "a"),
    ("NPK", "LDIM"): (3.5, 0.4, "b"),
    ("NPK", "LIPID"): (7.6, 0.6, "a"),
    ("NPK", "ALKY"): (16.3, 0.6, "a"),
    ("NPK", "NCOMP"): (3.8, 0.6, "a"),
    ("NPK", "PEPTI"): (6.5, 0.9, "a"),
    ("NPK", "SUBER"): (0.1, 0.0, "b"),
    ("NPK", "FATTY"): (0.6, 0.1, "b"),
    ("SA", "CHYDR"): (5.7, 0.3, "a"),
    ("SA", "PHLM"): (12.4, 0.5, "b"),
    ("SA", "LDIM"): (4.5, 0.3, "a"),
    ("SA", "LIPID"): (8.9, 0.3, "a"),
    ("SA", "ALKY"): (15.4, 0.5, "a"),
    ("SA", "NCOMP"): (2.5, 0.1, "a"),
    ("SA", "PEPTI"): (4.8, 0.4, "a"),
    ("SA", "SUBER"): (0.3, 0.1, "a"),
    ("SA", "FATTY"): (1.2, 0.2, "a"),
    ("CMA", "CHYDR"): (6.1, 0.9, "a"),
    ("CMA", "PHLM"): (14.1, 0.4, "a"),
    ("CMA", "LDIM"): (4.4, 0.1, "a"),
    ("CMA", "LIPID"): (8.3, 0.4, "a"),
    ("CMA", "ALKY"): (15.5, 0.7, "b"),
    ("CMA", "NCOMP"): (2.6, 0.6, "a"),
    ("CMA", "PEPTI"): (5.1, 0.4, "a"),
    ("CMA", "SUBER"): (0.2, 0.0, "b"),
    ("CMA", "FATTY"): (1.1, 0.2, "b"),
    ("CHA", "CHYDR"): (3.6, 0.2, "NA"),
    ("CHA", "PHLM"): (11.5, 0.2, "NA"),
    ("CHA", "LDIM"): (4.4, 0.2, "NA"),
    ("CHA", "LIPID"): (9.4, 0.1, "NA"),
    ("CHA", "ALKY"): (13.5, 0.7, "NA"),
    ("CHA", "NCOMP"): (1.7, 0.1, "NA"),
    ("CHA", "PEPTI"): (3.6, 0.2, "NA"),
    ("CHA", "SUBER"): (0.5, 0.1, "NA"),
    ("CHA", "FATTY"): (2.5, 0.2, "NA"),
}


def read_rows(relative: str) -> tuple[list[str], list[dict[str, str]]]:
    path = ROOT / relative
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


raw_meta = read_rows("data/raw/paper_metadata.csv")
raw_t2 = read_rows("data/raw/table02_pyfims_compound_classes.csv")
raw_curves = read_rows("data/raw/figure02_mass_spectra_curves.csv")
raw_peaks = read_rows("data/raw/figure02_peak_intensities.csv")
raw_ts = read_rows("data/raw/figure04_figure05_thermostability_check.csv")
sim = read_rows("data/synthetic/replicated_samples.csv")
stats = read_rows("results/statistical_results.csv")
comparison = read_rows("results/reproduction_comparison.csv")
dictionary = read_rows("docs/data_dictionary_zh.csv")

assert len(raw_t2[1]) == 36, "Table 2 must contain 36 treatment x compound records"
assert len(raw_curves[1]) == 1772, "Figure 2 must contain 2 x 886 curve points"
assert len(raw_peaks[1]) == 32, "Figure 2 must contain 2 x 16 marker peaks"
assert len(sim[1]) == 204, "Simulation table must contain 108 simulated + 96 audit rows"
assert len(stats[1]) == 54, "Statistics must contain 9 x 6 treatment pairs"
assert len(comparison[1]) == 54, "Comparison must contain 9 x 6 treatment pairs"

# Original extraction must match the canonical transcription from Table 2.
for row in raw_t2[1]:
    key = (row["treatment_code"], row["compound_class_code"])
    expected_mean, expected_sd, expected_group = EXPECTED_TABLE02[key]
    assert math.isclose(float(row["mean_value"]), expected_mean, abs_tol=1e-12), (
        f"Original mean mismatch for {key}"
    )
    assert math.isclose(float(row["sd_value"]), expected_sd, abs_tol=1e-12), (
        f"Original SD mismatch for {key}"
    )
    assert row["significance_group"] == expected_group, (
        f"Original significance group mismatch for {key}"
    )
    assert row["n_reported"] == "3", f"Original n mismatch for {key}"

raw_frames = [raw_meta[1], raw_t2[1], raw_curves[1], raw_peaks[1], raw_ts[1]]
for rows in raw_frames:
    assert all(all(value != "" for value in row.values()) for row in rows), (
        "Empty cells are not allowed; use literal NA"
    )
for rows in [raw_t2[1], raw_curves[1], raw_peaks[1], raw_ts[1]]:
    assert all(row["is_synthetic"] == "false" for row in rows), (
        "Every raw/digitized record must have is_synthetic=false"
    )

assert all(row["is_synthetic"] == "true" for row in sim[1])
assert all(row["is_synthetic"] == "true" for row in stats[1])
assert all(row["is_synthetic"] == "true" for row in comparison[1])
assert all(row["random_seed"] == "106661" for row in sim[1])
assert all(row["n_sim"] == "3" for row in sim[1])
assert all(row["simulation_formula"] == "mean_plus_z_times_sd" for row in sim[1])
assert {row["z_value"] for row in sim[1]} == {"-1", "0", "1"}
assert all(row["treatment_code"] in TREATMENTS for row in sim[1])
assert all(
    row["dataset_scope"] == "pyfims_compound_pct_tii"
    for row in sim[1]
    if row["simulation_status"] == "simulated"
)
assert all(row["source_sd"] == "NA" for row in raw_peaks[1])
assert all(row["simulated_value"] == "NA" for row in sim[1] if row["source_type"] == "digitized_figure")
assert all(DISCLAIMER in row["notes"] for row in sim[1] if row["simulation_status"] == "simulated")

# For every simulated Table 2 group, verify formula and exact recovery of the
# published mean and sample SD (ddof=1). The z vector [-1, 0, 1] guarantees both.
raw_t2_by_id = {row["extract_id"]: row for row in raw_t2[1]}
simulated_groups: dict[str, list[dict[str, str]]] = {}
for row in sim[1]:
    if row["dataset_scope"] == "pyfims_compound_pct_tii":
        simulated_groups.setdefault(row["source_extract_id"], []).append(row)

assert len(simulated_groups) == 36, "All 36 Table 2 records must yield simulated groups"
for source_id, rows in simulated_groups.items():
    source = raw_t2_by_id[source_id]
    source_mean = float(source["mean_value"])
    source_sd = float(source["sd_value"])
    assert len(rows) == 3
    assert {row["z_value"] for row in rows} == {"-1", "0", "1"}
    values = []
    for row in rows:
        z_value = float(row["z_value"])
        expected_value = source_mean + z_value * source_sd
        actual_value = float(row["simulated_value"])
        assert math.isclose(actual_value, expected_value, abs_tol=1e-9), (
            f"Formula mismatch for {source_id}"
        )
        values.append(actual_value)
    assert math.isclose(statistics.fmean(values), source_mean, abs_tol=1e-9), (
        f"Simulated mean does not match original for {source_id}"
    )
    assert math.isclose(statistics.stdev(values), source_sd, abs_tol=1e-9), (
        f"Simulated sample SD does not match original for {source_id}"
    )

report = (ROOT / "reports" / "reproduction_report.md").read_text(encoding="utf-8")
assert DISCLAIMER in report, "Report must contain the exact mandatory disclaimer"


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.local_links: set[str] = set()
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        for attribute in ("href", "src"):
            target = values.get(attribute)
            if target and not target.startswith(("#", "http://", "https://", "mailto:")):
                self.local_links.add(target)

    def handle_data(self, data: str) -> None:
        self.text_parts.append(data)


index_path = ROOT / "index.html"
assert index_path.exists(), "GitHub Pages index.html is missing"
site = SiteParser()
site.feed(index_path.read_text(encoding="utf-8"))
assert {"page-title", "background", "workflow", "results", "skill", "downloads"} <= site.ids
site_text = " ".join(site.text_parts)
for required in [
    DISCLAIMER,
    "课题背景",
    "复现结果",
    "paper-reproduce",
    "复现报告",
]:
    assert required in site_text, f"index.html is missing required content: {required}"
for target in site.local_links:
    relative = unquote(urlsplit(target).path)
    if not relative:
        continue
    assert (ROOT / relative).exists(), f"Broken local site link: {target}"
assert (ROOT / ".nojekyll").exists(), ".nojekyll is required for GitHub Pages"

dictionary_by_table: dict[str, set[str]] = {}
for row in dictionary[1]:
    dictionary_by_table.setdefault(row["table_name"], set()).add(row["column_name"])

expected_tables = {
    "paper_metadata.csv": raw_meta[0],
    "table02_pyfims_compound_classes.csv": raw_t2[0],
    "figure02_mass_spectra_curves.csv": raw_curves[0],
    "figure02_peak_intensities.csv": raw_peaks[0],
    "figure04_figure05_thermostability_check.csv": raw_ts[0],
    "replicated_samples.csv": sim[0],
    "statistical_results.csv": stats[0],
    "reproduction_comparison.csv": comparison[0],
}
for table_name, columns in expected_tables.items():
    missing = sorted(set(columns) - dictionary_by_table.get(table_name, set()))
    assert not missing, f"{table_name}: missing dictionary columns {missing}"

print("Validation passed.")
print(f"Table 2 records: {len(raw_t2[1])}")
print("Table 2 original mean/SD/significance match: 36/36")
print("Simulation mean/SD match original Table 2: 36/36")
print(f"Figure 2 curve points: {len(raw_curves[1])}")
print(f"Simulation rows: {len(sim[1])}")
print(f"Statistical result rows: {len(stats[1])}")
print(f"Comparison rows: {len(comparison[1])}")
print(f"Dictionary rows: {len(dictionary[1])}")
print(f"Site local links checked: {len(site.local_links)}")
print("GitHub Pages index.html: generated and valid")
