from __future__ import annotations

import html
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap


plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"

DISCLAIMER = (
    "本数据并非作者原始观测值，而是根据原文表 2 与图 2 的均值、标准差重建的模拟数据，"
    "仅用于复现流程和统计方法演示；图 2 部分峰强度为图像数字化估计，重复数 n 为假设值。"
)


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False, dtype=str)


table02 = read_csv(RAW / "table02_pyfims_compound_classes.csv")
curves = read_csv(RAW / "figure02_mass_spectra_curves.csv")
peaks = read_csv(RAW / "figure02_peak_intensities.csv")
sim = read_csv(ROOT / "data" / "synthetic" / "replicated_samples.csv")
stats = read_csv(RESULTS / "statistical_results.csv")
comparison = read_csv(RESULTS / "reproduction_comparison.csv")
sensitivity = read_csv(RESULTS / "sensitivity_summary.csv")

treatments = ["NPK", "SA", "CMA", "CHA"]
compound_order = ["CHYDR", "PHLM", "LDIM", "LIPID", "ALKY", "NCOMP", "PEPTI", "SUBER", "FATTY"]
compound_zh = (
    table02.drop_duplicates("compound_class_code")
    .set_index("compound_class_code")["compound_class_name_zh"]
    .to_dict()
)
pair_order = [
    ("NPK", "SA"),
    ("NPK", "CMA"),
    ("NPK", "CHA"),
    ("SA", "CMA"),
    ("SA", "CHA"),
    ("CMA", "CHA"),
]


def ordered_frame(frame: pd.DataFrame, keys: list[str], order: list[str]) -> pd.DataFrame:
    frame = frame.copy()
    frame["_order"] = frame[keys[0]].map({value: index for index, value in enumerate(order)})
    return frame.sort_values(["_order"] + keys[1:]).drop(columns="_order")


# Original-vs-Tukey comparison matrix.
status_map = {
    "consistent": 0,
    "inconsistent": 1,
    "not_verifiable": 2,
}
status_lookup = {
    (
        row["variable_code"],
        *tuple(sorted([row["treatment_1"], row["treatment_2"]])),
    ): row[
        "tukey_comparison_status"
    ]
    for _, row in comparison.iterrows()
}
matrix = np.full((len(compound_order), len(pair_order)), 2)
for row_index, compound in enumerate(compound_order):
    for column_index, (first, second) in enumerate(pair_order):
        key = tuple(sorted([first, second]))
        matrix[row_index, column_index] = status_map[
            status_lookup[(compound, key[0], key[1])]
        ]

fig, axis = plt.subplots(figsize=(12, 6.6), constrained_layout=True)
color_map = ListedColormap(["#badbcc", "#f4b6aa", "#e4e7ec"])
axis.imshow(matrix, cmap=color_map, vmin=0, vmax=2, aspect="auto")
axis.set_xticks(
    np.arange(len(pair_order)),
    [f"{first}–{second}" for first, second in pair_order],
    rotation=25,
    ha="right",
)
axis.set_yticks(
    np.arange(len(compound_order)),
    [f"{code} · {compound_zh[code]}" for code in compound_order],
)
labels = {
    0: "一致",
    1: "不一致",
    2: "不可验证",
}
for row_index, compound in enumerate(compound_order):
    for column_index, (first, second) in enumerate(pair_order):
        key = tuple(sorted([first, second]))
        status = status_lookup[(compound, key[0], key[1])]
        axis.text(
            column_index,
            row_index,
            labels[status_map[status]],
            ha="center",
            va="center",
            fontsize=9,
        )
axis.set_xticks(np.arange(-0.5, len(pair_order), 1), minor=True)
axis.set_yticks(np.arange(-0.5, len(compound_order), 1), minor=True)
axis.grid(which="minor", color="white", linewidth=2)
axis.tick_params(which="minor", bottom=False, left=False)
axis.set_title("原文显著性字母与 Tukey HSD 的逐对比较", fontsize=14, pad=14)
fig.text(0.5, -0.02, DISCLAIMER, ha="center", va="top", fontsize=9, wrap=True)
comparison_plot = RESULTS / "reproduction_status_matrix.png"
fig.savefig(comparison_plot, dpi=220, bbox_inches="tight")
plt.close(fig)


anova_rows = (
    stats[stats["analysis_status"] == "complete"]
    .drop_duplicates("variable_code")[["variable_code", "levene_p_value", "anova_f", "anova_p_value"]]
    .copy()
)
anova_rows["_order"] = anova_rows["variable_code"].map(
    {value: index for index, value in enumerate(compound_order)}
)
anova_rows = anova_rows.sort_values("_order")


def format_p(value: str) -> str:
    number = float(value)
    if number < 0.001:
        return f"{number:.2e}"
    return f"{number:.4f}"


anova_html_rows = []
for _, row in anova_rows.iterrows():
    code = row["variable_code"]
    anova_html_rows.append(
        "<tr>"
        f"<td><strong>{html.escape(code)}</strong><span>{html.escape(compound_zh[code])}</span></td>"
        f"<td>{format_p(row['levene_p_value'])}</td>"
        f"<td>{float(row['anova_f']):.2f}</td>"
        f"<td>{format_p(row['anova_p_value'])}</td>"
        f"<td><span class='pill good'>显著</span></td>"
        "</tr>"
    )

table02_html_rows = []
for code in compound_order:
    cells = []
    for treatment in treatments:
        row = table02[
            (table02["compound_class_code"] == code)
            & (table02["treatment_code"] == treatment)
        ].iloc[0]
        letter = "" if row["significance_group"] == "NA" else row["significance_group"]
        cells.append(
            f"<td><strong>{row['mean_value']}<small> ± {row['sd_value']}</small></strong>"
            f"<sup>{html.escape(letter)}</sup></td>"
        )
    table02_html_rows.append(
        "<tr>"
        f"<td><strong>{code}</strong><span>{html.escape(compound_zh[code])}</span></td>"
        + "".join(cells)
        + "</tr>"
    )

sensitivity_html_rows = []
for _, row in sensitivity.iterrows():
    code = row["variable_code"]
    sensitivity_html_rows.append(
        "<tr>"
        f"<td><strong>{code}</strong><span>{html.escape(compound_zh[code])}</span></td>"
        f"<td>{row['tukey_significant_pairs']}</td>"
        f"<td>{row['lsd_significant_pairs']}</td>"
        f"<td>{row['duncan_significant_pairs']}</td>"
        "</tr>"
    )

comparison_counts = comparison["tukey_comparison_status"].value_counts().to_dict()
simulated_rows = int((sim["simulation_status"] == "simulated").sum())
audit_rows = int((sim["simulation_status"] == "not_estimable").sum())
curve_counts = curves["treatment_code"].value_counts().to_dict()

html_template = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Magid et al. (2025) SOM 组成文献结果复现｜D2RS + AI4S 课程项目">
  <title>Paper Reproduce · SOM 组成文献复现</title>
  <style>
    :root {
      --ink: #17333d;
      --muted: #60727a;
      --paper: #f6f4eb;
      --surface: #fffdf7;
      --teal: #287c7a;
      --teal-soft: #d9efeb;
      --lime: #d6ef78;
      --amber: #b86714;
      --amber-soft: #f8ead4;
      --rose: #b85d55;
      --line: #dde4df;
      --shadow: 0 18px 50px rgba(28, 52, 56, .09);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at 88% 3%, rgba(214,239,120,.28), transparent 24rem),
        linear-gradient(180deg, #f8f7f1 0, var(--paper) 100%);
      font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", system-ui, sans-serif;
      line-height: 1.72;
    }
    a { color: inherit; }
    .topbar {
      position: sticky; top: 0; z-index: 20;
      display: flex; align-items: center; justify-content: space-between;
      gap: 24px; padding: 13px clamp(18px, 4vw, 64px);
      color: white; background: rgba(18, 42, 53, .94);
      backdrop-filter: blur(14px); border-bottom: 1px solid rgba(255,255,255,.12);
    }
    .brand { display: flex; align-items: center; gap: 12px; font-weight: 800; letter-spacing: .04em; }
    .brand-mark {
      display: grid; place-items: center; width: 38px; height: 38px; border-radius: 11px;
      color: #163039; background: var(--lime); font: 900 16px/1 Georgia, serif;
    }
    nav { display: flex; flex-wrap: wrap; gap: 18px; font-size: 14px; }
    nav a { color: #dfe9e8; text-decoration: none; }
    nav a:hover { color: var(--lime); }
    main { width: min(1180px, calc(100% - 36px)); margin: 0 auto; padding: 38px 0 72px; }
    .hero {
      position: relative; overflow: hidden; display: grid;
      grid-template-columns: 1.5fr .8fr; gap: 34px;
      padding: clamp(30px, 5vw, 64px); color: white; border-radius: 28px;
      background:
        radial-gradient(circle at 84% 18%, rgba(214,239,120,.23), transparent 15rem),
        linear-gradient(135deg, #173646 0%, #22586a 58%, #2b6f79 100%);
      box-shadow: var(--shadow);
    }
    .hero:after {
      content: "Py-FIMS"; position: absolute; right: -12px; bottom: -38px;
      font: 900 92px/1 Georgia, serif; color: rgba(255,255,255,.05); letter-spacing: -.05em;
    }
    .eyebrow { margin: 0 0 12px; color: var(--lime); font-size: 13px; font-weight: 800; letter-spacing: .14em; }
    h1 { margin: 0 0 18px; max-width: 760px; font-size: clamp(32px, 5vw, 58px); line-height: 1.15; letter-spacing: -.035em; }
    .hero-copy { max-width: 760px; color: #dce8e6; font-size: 17px; }
    .hero-meta { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 24px; }
    .chip { padding: 7px 12px; border: 1px solid rgba(255,255,255,.22); border-radius: 999px; color: #edf5f3; font-size: 13px; }
    .hero-stats { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; align-content: center; }
    .hero-stat { padding: 18px; border: 1px solid rgba(255,255,255,.16); border-radius: 18px; background: rgba(10,35,43,.25); }
    .hero-stat strong { display: block; font: 900 34px/1.1 Georgia, serif; color: var(--lime); }
    .hero-stat span { color: #d5e3e1; font-size: 13px; }
    .disclaimer {
      margin: 20px 0 0; padding: 18px 22px; border-left: 5px solid var(--amber);
      border-radius: 12px; color: #513d27; background: #fff3dc; font-weight: 700;
    }
    section { padding-top: 62px; scroll-margin-top: 68px; }
    .section-head { display: flex; align-items: end; justify-content: space-between; gap: 20px; margin-bottom: 22px; }
    .section-head h2 { margin: 0; font-size: clamp(26px, 3.5vw, 40px); line-height: 1.2; letter-spacing: -.025em; }
    .section-head p { max-width: 520px; margin: 0; color: var(--muted); }
    .grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
    .card {
      padding: 24px; border: 1px solid rgba(45,72,76,.12); border-radius: 20px;
      background: rgba(255,253,247,.92); box-shadow: 0 10px 28px rgba(30,54,54,.05);
    }
    .card h3 { margin: 0 0 10px; font-size: 20px; }
    .card p:last-child { margin-bottom: 0; }
    .eyebrow-dark { color: var(--teal); font-size: 12px; font-weight: 900; letter-spacing: .12em; text-transform: uppercase; }
    .metric-card { min-height: 150px; }
    .metric-card strong { display: block; margin: 10px 0 3px; color: var(--teal); font: 900 38px/1 Georgia, serif; }
    .metric-card small { color: var(--muted); }
    .paper-card { border-top: 5px solid var(--teal); }
    .paper-title { font: 700 20px/1.5 Georgia, serif; }
    .doi { color: var(--teal); font-weight: 800; word-break: break-all; }
    .flow {
      display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px;
      counter-reset: step;
    }
    .flow-item { position: relative; padding: 20px 15px 18px; border-radius: 16px; background: #edf3ee; }
    .flow-item:before {
      counter-increment: step; content: counter(step);
      display: grid; place-items: center; width: 28px; height: 28px; margin-bottom: 10px;
      border-radius: 50%; background: var(--teal); color: white; font: 700 13px/1 Georgia, serif;
    }
    .flow-item strong { display: block; margin-bottom: 4px; }
    .flow-item span { color: var(--muted); font-size: 13px; }
    .figure-card { padding: 16px; }
    .figure-card h3 { padding: 6px 8px 0; }
    .figure-card img { display: block; width: 100%; height: auto; margin-top: 10px; border: 1px solid var(--line); border-radius: 13px; background: white; }
    .figure-note { padding: 8px; color: var(--muted); font-size: 13px; }
    .table-wrap { overflow-x: auto; border-radius: 16px; border: 1px solid var(--line); background: var(--surface); }
    table { width: 100%; border-collapse: collapse; min-width: 760px; font-size: 14px; }
    th, td { padding: 12px 14px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: middle; }
    th { color: #31515b; background: #edf3ef; font-size: 12px; letter-spacing: .04em; }
    tr:last-child td { border-bottom: 0; }
    td span { display: block; color: var(--muted); font-size: 12px; }
    td small { color: var(--muted); font-size: 11px; font-weight: 500; }
    td sup { color: var(--teal); font-weight: 900; }
    .pill { display: inline-block; padding: 4px 9px; border-radius: 999px; font-size: 12px; font-weight: 800; }
    .pill.good { color: #205b45; background: #dcefdf; }
    .summary-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 18px; }
    .summary-box { padding: 18px; border-radius: 16px; background: #edf4f1; }
    .summary-box strong { display: block; color: var(--teal); font: 900 30px/1 Georgia, serif; }
    .summary-box span { color: var(--muted); font-size: 13px; }
    .callout { padding: 22px; border-radius: 18px; background: var(--teal-soft); border-left: 5px solid var(--teal); }
    .warn { background: var(--amber-soft); border-left-color: var(--amber); }
    code, pre { font-family: "Cascadia Code", Consolas, monospace; }
    pre {
      margin: 12px 0 0; padding: 16px; overflow-x: auto; border-radius: 14px;
      color: #dce8e7; background: #16313d; line-height: 1.55;
    }
    .command-box { display: flex; align-items: center; gap: 12px; margin-top: 12px; }
    .command-box code { flex: 1; padding: 13px 15px; overflow-x: auto; border-radius: 12px; color: #dce8e7; background: #16313d; white-space: nowrap; }
    button, .button {
      display: inline-flex; align-items: center; justify-content: center; gap: 8px;
      padding: 11px 16px; border: 0; border-radius: 11px; cursor: pointer;
      color: #16313d; background: var(--lime); font: 800 14px/1 inherit; text-decoration: none;
    }
    .button.secondary { color: var(--teal); background: #e5f0ed; }
    .link-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; }
    .checks { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin: 0; padding: 0; list-style: none; }
    .checks li { padding: 12px 14px; border-radius: 12px; background: #edf5f1; }
    .checks li:before { content: "✓"; margin-right: 8px; color: var(--teal); font-weight: 900; }
    .order { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 14px; }
    .order span { padding: 6px 10px; border-radius: 9px; background: #e9f1ef; }
    .order b { color: var(--muted); }
    footer { margin-top: 70px; padding: 30px 0 0; border-top: 1px solid var(--line); color: var(--muted); font-size: 13px; }
    .toast { position: fixed; right: 22px; bottom: 22px; z-index: 30; padding: 11px 16px; border-radius: 12px; color: white; background: var(--ink); opacity: 0; transform: translateY(12px); transition: .25s; pointer-events: none; }
    .toast.show { opacity: 1; transform: none; }
    @media (max-width: 960px) {
      .hero, .grid-2 { grid-template-columns: 1fr; }
      .grid-3 { grid-template-columns: 1fr 1fr; }
      .flow { grid-template-columns: repeat(3, 1fr); }
      .summary-grid { grid-template-columns: 1fr 1fr; }
      nav { display: none; }
    }
    @media (max-width: 640px) {
      main { width: min(100% - 24px, 1180px); padding-top: 18px; }
      .hero { padding: 30px 22px; border-radius: 22px; }
      .hero-stats, .grid-3, .flow { grid-template-columns: 1fr; }
      .section-head { display: block; }
      .section-head p { margin-top: 8px; }
      .checks { grid-template-columns: 1fr; }
      .summary-grid { grid-template-columns: 1fr 1fr; }
      .command-box { align-items: stretch; flex-direction: column; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="brand"><span class="brand-mark">AI₂</span><span>D2RS + AI4S · 文献结果复现</span></div>
    <nav aria-label="页面导航">
      <a href="#background">课题背景</a>
      <a href="#workflow">复现流程</a>
      <a href="#results">复现结果</a>
      <a href="#skill">Skill 设计</a>
      <a href="#downloads">报告与数据</a>
    </nav>
  </header>

  <main>
    <section class="hero" aria-labelledby="page-title">
      <div>
        <p class="eyebrow">PAPER REPRODUCE · SOIL ORGANIC MATTER</p>
        <h1 id="page-title">长期超高量有机施肥如何改变土壤有机质组成？</h1>
        <div class="hero-copy">
          <p>本项目复现 Magid 等（2025）发表于 <em>Soil &amp; Tillage Research</em> 的论文，聚焦 Py-FIMS 分子组成、热稳定性与 SOM 稳定性。核心重建原文 Table 2 和 Figure 2，并将完整流程封装为可调用 Skill。</p>
        </div>
        <div class="hero-meta">
          <span class="chip">课程：D2RS + AI4S</span>
          <span class="chip">DOI：10.1016/j.still.2025.106661</span>
          <span class="chip">CC BY 4.0</span>
          <span class="chip">Python 3.12</span>
        </div>
      </div>
      <div class="hero-stats" aria-label="核心指标">
        <div class="hero-stat"><strong>36</strong><span>Table 2 原始汇总记录</span></div>
        <div class="hero-stat"><strong>1,772</strong><span>Figure 2 矢量谱线记录</span></div>
        <div class="hero-stat"><strong>108</strong><span>有效模拟观测</span></div>
        <div class="hero-stat"><strong>9</strong><span>Py-FIMS 化合物类别</span></div>
      </div>
    </section>

    <div class="disclaimer">{{DISCLAIMER}}</div>

    <section id="background">
      <div class="section-head">
        <div><p class="eyebrow-dark">01 · CONTEXT</p><h2>课题背景与文献</h2></div>
        <p>长期有机投入既增加碳输入，也重塑分子组成和矿物结合过程。评价“稳定碳”需要同时观察 SOC 数量、化学组成和热稳定性。</p>
      </div>
      <div class="grid-2">
        <article class="card paper-card">
          <p class="eyebrow-dark">FIXED REFERENCE</p>
          <p class="paper-title">The effect of long-term, extremely high organic fertilization on the composition of soil organic matter</p>
          <p>Jakob Magid · Gerald Jandl · Dorette Sophie Müller-Stöver · Peter Karl Leinweber</p>
          <p><em>Soil &amp; Tillage Research</em>, 2025, 253, 106661</p>
          <p class="doi">DOI: 10.1016/j.still.2025.106661</p>
          <div class="link-row">
            <a class="button secondary" href="paper/magid-2025.pdf">打开开放获取论文</a>
            <a class="button secondary" href="paper/citation.bib">BibTeX</a>
          </div>
        </article>
        <article class="card">
          <p class="eyebrow-dark">EXPERIMENT</p>
          <h3>CRUCIAL 长期定位试验</h3>
          <p>丹麦 2003 年建立的随机区组试验，2019 年采样。本研究使用约 17 年后耕层土壤混合样，田间重复数为 3。</p>
          <div class="order"><b>4 个处理</b><span>NPK 化肥对照</span><span>SA 污水污泥</span><span>CMA 牛粪</span><span>CHA 生活垃圾堆肥</span></div>
          <div class="link-row">
            <a class="button secondary" href="docs/course_submission.md">课程项目说明</a>
          </div>
        </article>
      </div>
    </section>

    <section id="workflow">
      <div class="section-head">
        <div><p class="eyebrow-dark">02 · WORKFLOW</p><h2>从论文到可验证结果</h2></div>
        <p>所有步骤由自定义 Skill 自动串联，并受同一套硬约束和验收器保护。</p>
      </div>
      <div class="flow">
        <div class="flow-item"><strong>文献与范围</strong><span>锁定 DOI、Table 2、Figure 2 与限定核对范围</span></div>
        <div class="flow-item"><strong>原始提取</strong><span>人工转录 Table 2；提取 PDF 矢量谱线</span></div>
        <div class="flow-item"><strong>模拟构造</strong><span>n=3，seed=106661，z=[-1,0,1]</span></div>
        <div class="flow-item"><strong>统计检验</strong><span>Levene → ANOVA → Tukey HSD</span></div>
        <div class="flow-item"><strong>敏感性分析</strong><span>LSD 与 Duncan 单独保存</span></div>
        <div class="flow-item"><strong>验收发布</strong><span>公式、均值/SD、图表与声明自动验收</span></div>
      </div>
      <div class="grid-3" style="margin-top:18px">
        <article class="card metric-card"><span class="eyebrow-dark">RAW</span><strong>36</strong><small>4 处理 × 9 化合物 Table 2</small></article>
        <article class="card metric-card"><span class="eyebrow-dark">SPECTRA</span><strong>2 × 886</strong><small>NPK 与 CHA 的 m/z 15–900 谱线</small></article>
        <article class="card metric-card"><span class="eyebrow-dark">AUDIT</span><strong>96</strong><small>Figure 2 单峰 SD 缺失的审计记录</small></article>
      </div>
    </section>

    <section id="results">
      <div class="section-head">
        <div><p class="eyebrow-dark">03 · RESULTS</p><h2>复现结果与图表</h2></div>
        <p>Table 2 用于统计模拟；Figure 2 用于谱图重建。两者没有混入同一张数据表。</p>
      </div>

      <div class="summary-grid">
        <div class="summary-box"><strong>36/36</strong><span>原始均值、SD、字母匹配</span></div>
        <div class="summary-box"><strong>36/36</strong><span>模拟均值与样本 SD 匹配</span></div>
        <div class="summary-box"><strong>9/9</strong><span>Levene 未拒绝方差齐性</span></div>
        <div class="summary-box"><strong>9/9</strong><span>单因素 ANOVA 显著</span></div>
      </div>

      <div class="grid-2">
        <article class="card figure-card">
          <h3>Table 2 · Py-FIMS 化合物类别组成</h3>
          <img src="results/table02_reproduction.png" alt="Table 2 九类 Py-FIMS 化合物均值与标准差复现图">
          <p class="figure-note">柱高为原文均值，误差线为原文 SD。CHA 的显著性字母在原文表中未显示，数据表保持 NA。</p>
        </article>
        <article class="card figure-card">
          <h3>Figure 2 · Py-FIMS 质谱重建</h3>
          <img src="results/figure02_reproduction.png" alt="NPK 与 CHA 的 Figure 2 Py-FIMS 质谱复现图">
          <p class="figure-note">NPK 和 CHA 各 886 个峰，由开放获取 PDF 的矢量线条换算为相对强度 %TII。</p>
        </article>
      </div>

      <div class="grid-2" style="margin-top:20px">
        <article class="card figure-card">
          <h3>原文显著性与 Tukey HSD 对比</h3>
          <img src="results/reproduction_status_matrix.png" alt="原文显著性与 Tukey HSD 对比矩阵">
          <p class="figure-note">一致 {{CONSISTENT}} 组；不一致 {{INCONSISTENT}} 组；不可验证 {{NOT_VERIFIABLE}} 组。</p>
        </article>
        <article class="card figure-card">
          <h3>多重比较敏感性分析</h3>
          <img src="results/sensitivity_summary.png" alt="Tukey HSD、LSD、Duncan 显著对数对比图">
          <p class="figure-note">LSD、Duncan 只在 CHYDR、NCOMP、PEPTI 中比 Tukey HSD 检出更多显著处理对。</p>
        </article>
      </div>

      <div class="card" style="margin-top:20px">
        <p class="eyebrow-dark">ANOVA SUMMARY</p>
        <h3>Levene 与单因素 ANOVA</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>化合物类别</th><th>Levene p</th><th>ANOVA F</th><th>ANOVA p</th><th>结论</th></tr></thead>
            <tbody>{{ANOVA_ROWS}}</tbody>
          </table>
        </div>
      </div>

      <div class="card" style="margin-top:20px">
        <p class="eyebrow-dark">SOURCE TABLE 2</p>
        <h3>原文 Table 2 数值核对</h3>
        <p>均值和标准差均按原文转录；CHA 行中原文没有印出显著性上标字母，因此留空，不在数据文件中反向补写。</p>
        <div class="table-wrap">
          <table>
            <thead><tr><th>化合物类别</th><th>NPK</th><th>SA</th><th>CMA</th><th>CHA</th></tr></thead>
            <tbody>{{TABLE02_ROWS}}</tbody>
          </table>
        </div>
      </div>

      <div class="card" style="margin-top:20px">
        <p class="eyebrow-dark">SENSITIVITY COUNTS</p>
        <h3>三类多重比较的显著处理对数</h3>
        <div class="table-wrap">
          <table>
            <thead><tr><th>化合物类别</th><th>Tukey HSD</th><th>LSD</th><th>Duncan</th></tr></thead>
            <tbody>{{SENSITIVITY_ROWS}}</tbody>
          </table>
        </div>
      </div>
    </section>

    <section id="skill">
      <div class="section-head">
        <div><p class="eyebrow-dark">04 · SKILL</p><h2>paper-reproduce 自动复现</h2></div>
        <p>Skill 不只写文字说明，而是直接调用仓库中的提取、分析、网站生成和验收脚本。</p>
      </div>
      <div class="grid-2">
        <article class="card">
          <p class="eyebrow-dark">AUTOMATION</p>
          <h3>一条命令完成闭环</h3>
          <p>入口脚本自动定位项目根目录，检查依赖，依次执行来源提取、统计分析、网站生成和固定断言。</p>
          <div class="command-box">
            <code id="run-command">python skills/paper-reproduce/scripts/run_reproduction.py</code>
            <button type="button" onclick="copyCommand()">复制命令</button>
          </div>
          <div class="link-row">
            <a class="button secondary" href="skills/paper-reproduce/SKILL.md">查看 SKILL.md</a>
            <a class="button secondary" href="skills/paper-reproduce/scripts/run_reproduction.py">运行入口源码</a>
          </div>
        </article>
        <article class="card">
          <p class="eyebrow-dark">HARD CONSTRAINTS</p>
          <h3>可审计的固定规则</h3>
          <ul class="checks">
            <li>缺失值统一为 NA</li>
            <li>is_synthetic 只用 true/false</li>
            <li>原始表与模拟表分存</li>
            <li>NPK / SA / CMA / CHA 固定</li>
            <li>seed=106661，n_sim=3</li>
            <li>value = mean + z × sd</li>
            <li>Tukey 为主，LSD/Duncan 为敏感性</li>
            <li>验收失败不得报告完成</li>
          </ul>
        </article>
      </div>
    </section>

    <section class="grid-2" aria-label="复现结论与限制">
      <article class="callout">
        <p class="eyebrow-dark">CONCLUSIONS</p>
        <h3>复现结论</h3>
        <p>9 类化合物的均值、SD 和原文显著性已完整整理；模拟数据精确恢复原文均值与样本 SD。Tukey HSD 与原文可验证字母有 {{CONSISTENT}} 组一致、{{INCONSISTENT}} 组不一致，说明原始重复结构、原文后验方法和数字化的不确定性都会影响显著性。</p>
      </article>
      <article class="callout warn">
        <p class="eyebrow-dark">BOUNDARIES</p>
        <h3>限制与学术诚信</h3>
        <p>Figure 2 只展示 NPK 与 CHA 且没有单峰 SD；CHA 的 Table 2 没有显著性字母；Figure 4/5 只做数值和定性核对。模拟数据用于复现流程，不代表作者原始重复观测。</p>
      </article>
    </section>

    <section id="downloads">
      <div class="section-head">
        <div><p class="eyebrow-dark">05 · OUTPUTS</p><h2>报告、数据与代码</h2></div>
        <p>所有链接均使用相对路径，可直接随仓库发布到 GitHub Pages。</p>
      </div>
      <div class="grid-3">
        <article class="card">
          <p class="eyebrow-dark">REPORT</p><h3>复现报告</h3>
          <p>方法、ANOVA、原文对比、敏感性分析和限制。</p>
          <div class="link-row"><a class="button" href="reports/reproduction_report.md">打开报告</a></div>
        </article>
        <article class="card">
          <p class="eyebrow-dark">RESULTS</p><h3>统计与对比数据</h3>
          <p>54 行统计检验和 54 行原文对比结果。</p>
          <div class="link-row">
            <a class="button secondary" href="results/statistical_results.csv">统计结果</a>
            <a class="button secondary" href="results/reproduction_comparison.csv">对比结果</a>
          </div>
        </article>
        <article class="card">
          <p class="eyebrow-dark">DATA</p><h3>原始、模拟与字典</h3>
          <p>原始提取和模拟重复严格分文件保存。</p>
          <div class="link-row">
            <a class="button secondary" href="data/synthetic/replicated_samples.csv">模拟数据</a>
            <a class="button secondary" href="docs/data_dictionary_zh.csv">数据字典</a>
          </div>
        </article>
      </div>
      <div class="link-row">
        <a class="button secondary" href="docs/course_submission.md">课程提交项目说明</a>
        <a class="button secondary" href="results/validation_summary.txt">最终验收日志</a>
        <a class="button secondary" href="analysis/analyze.py">分析代码</a>
        <a class="button secondary" href="analysis/extract_sources.py">提取代码</a>
      </div>
    </section>

    <footer>
      <p><strong>学术诚信声明：</strong>{{DISCLAIMER}}</p>
      <p>D2RS + AI4S 课程项目 · Magid et al. (2025) · Soil &amp; Tillage Research 253, 106661 · DOI: 10.1016/j.still.2025.106661</p>
    </footer>
  </main>

  <div class="toast" id="toast">命令已复制</div>
  <script>
    function copyCommand() {
      const text = document.getElementById('run-command').textContent;
      navigator.clipboard.writeText(text).then(() => {
        const toast = document.getElementById('toast');
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 1600);
      });
    }
  </script>
</body>
</html>
"""

replacements = {
    "{{DISCLAIMER}}": html.escape(DISCLAIMER),
    "{{ANOVA_ROWS}}": "".join(anova_html_rows),
    "{{TABLE02_ROWS}}": "".join(table02_html_rows),
    "{{SENSITIVITY_ROWS}}": "".join(sensitivity_html_rows),
    "{{CONSISTENT}}": str(comparison_counts.get("consistent", 0)),
    "{{INCONSISTENT}}": str(comparison_counts.get("inconsistent", 0)),
    "{{NOT_VERIFIABLE}}": str(comparison_counts.get("not_verifiable", 0)),
}

rendered = html_template
for marker, value in replacements.items():
    rendered = rendered.replace(marker, value)

index_path = ROOT / "index.html"
index_path.write_text(rendered, encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")

print(f"Wrote {comparison_plot}")
print(f"Wrote {index_path} ({len(rendered)} characters)")
