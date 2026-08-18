
<div align="center">

# 🧪 SciAnalyst

**Scientific visualization, statistical analysis & adversarial guardrails — one `import` away.**

[![PyPI](https://img.shields.io/badge/pypi-v0.2.0-blue?logo=pypi&logoColor=white&style=flat-square)]()
[![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white&style=flat-square)]()
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)]()
[![Tests](https://img.shields.io/badge/tests-112/112-green?logo=pytest&style=flat-square)]()

**Create visually stunning, statistically rigorous figures with minimal code.**
Built on matplotlib · seaborn compatible · Adobe Illustrator ready

<p align="center">
  <img src="SciAnalyst.png" alt="SciAnalyst overview" width="100%">
</p>

</div>

---

## ✨ What is SciAnalyst?

SciAnalyst is **three things in one package:**

| Layer | What it does | For whom |
|-------|-------------|----------|
| 🎨 **Plot Library** | 40+ publication-ready plot types with A4-optimized layouts | Every scientist |
| 🧪 **Viz Guide** | Intelligent chart chooser that recommends plots + stats from your data | Data analysts |
| 🛡️ **Guardrail System** | 36 adversarial tests that catch pseudoreplication, causal overreach | ML researchers |

## 🚀 Quick Start

```python
import scianalyst as sa

# Load built-in dataset
df = sa.load_dataset("penguins")

# One line → publication figure
sa.raincloud(data=df, x="species", y="body_mass_g")
sa.save("figure.svg")  # SVG with editable fonts, 600 DPI
```

## 📊 Gallery

See all plots in the [full gallery](https://scianalyst.readthedocs.io).

### Distribution
| Plot | Preview | Code |
|------|---------|------|
| **Raincloud** | ![raincloud](docs/source/_static/gallery/plot_raincloud.svg) | `sa.raincloud(data, x, y)` |
| **Half Violin** | ![half_violin](docs/source/_static/gallery/plot_half_violin.svg) | `sa.half_violin(data, x, y)` |
| **Ridgeline** | ![ridgeline](docs/source/_static/gallery/plot_ridgeline.svg) | `sa.ridgeline(data, x, y)` |
| **ECDF** | ![ecdf](docs/source/_static/gallery/plot_ecdf.svg) | `sa.ecdf(data, x, hue)` |
| **Boxen (letter-value)** | ![boxen](docs/source/_static/gallery/plot_boxen.svg) | `sa.boxen(data, x, y)` |
| **Mirrored Density** | ![mirrored](docs/source/_static/gallery/plot_mirrored_density.svg) | `sa.mirrored_density(d1, d2)` |
| **Histogram** | ![histogram](docs/source/_static/gallery/plot_histogram.svg) | `sa.distribution_histogram(data, x)` |

### Comparison
| Plot | Preview | Code |
|------|---------|------|
| **Box + Violin + Beeswarm** | ![box_violin](docs/source/_static/gallery/plot_box_violin_beeswarm.svg) | `sa.box_violin_beeswarm(data, x, y)` |
| **Paired Dot** | ![paired_dot](docs/source/_static/gallery/plot_paired_dot.svg) | `sa.paired_dot(data, x, y, subject)` |
| **Dumbbell** | ![dumbbell](docs/source/_static/gallery/plot_dumbbell.svg) | `sa.dumbbell(data, pairs_col, value_col)` |
| **Slopegraph** | ![slopegraph](docs/source/_static/gallery/plot_slopegraph.svg) | `sa.slopegraph(data, x, y, subject)` |
| **Bump Chart** | ![bump](docs/source/_static/gallery/plot_bump_chart.svg) | `sa.bump_chart(data, time_col, rank_col, id_col)` |

### Correlation
| Plot | Preview | Code |
|------|---------|------|
| **Scatter + Regression** | ![scatter](docs/source/_static/gallery/plot_scatter.svg) | `sa.scatter_regression(data, x, y)` |
| **Correlation Heatmap** | ![corr_heat](docs/source/_static/gallery/plot_correlation_heatmap.svg) | `sa.correlation_heatmap(data)` |
| **Split-Triangle Heatmap** | ![split_heat](docs/source/_static/gallery/plot_split_heatmap.svg) | `sa.split_heatmap(data, upper, lower)` |
| **Bubble Heatmap** | ![bubble](docs/source/_static/gallery/plot_bubble_heatmap.svg) | `sa.bubble_heatmap(data, effect_col, p_col)` |
| **Pair Matrix** | ![pair](docs/source/_static/gallery/plot_pair_matrix.svg) | `sa.pair_matrix(data)` |

### Benchmarking
| Plot | Preview | Code |
|------|---------|------|
| **Critical Difference** | ![cd](docs/source/_static/gallery/plot_critical_difference.svg) | `sa.critical_difference(ranks, labels)` |
| **Win–Tie–Loss** | ![wtl](docs/source/_static/gallery/plot_win_tie_loss.svg) | `sa.win_tie_loss(matrix, row_labels, col_labels)` |
| **Performance Landscape** | ![perf](docs/source/_static/gallery/plot_performance_landscape.svg) | `sa.performance_landscape(x, y, z)` |

### Advanced
| Plot | Preview | Code |
|------|---------|------|
| **State Compass** | ![compass](docs/source/_static/gallery/plot_state_compass.svg) | `sa.state_compass(disease, healthy, ...)` |
| **Embedding Scatter** | ![embed](docs/source/_static/gallery/plot_embedding.svg) | `sa.embedding_scatter(X, y, marginal)` |
| **Circular Heatmap** | ![circ](docs/source/_static/gallery/plot_circular_heatmap.svg) | `sa.circular_heatmap(values)` |
| **UpSet** | ![upset](docs/source/_static/gallery/plot_upset.svg) | `sa.upset_plot(sets)` |
| **Sankey Flow** | ![sankey](docs/source/_static/gallery/plot_sankey.svg) | `sa.sankey_flow(stages, widths)` |
| **Molecular Attribution** | ![mol](docs/source/_static/gallery/plot_molecular_attribution.svg) | `sa.molecular_attribution(atoms, bonds, imp)` |

## 🧭 Viz Guide — Intelligent Chart Chooser

SciAnalyst includes an automatic chart chooser that analyzes your data and recommends:

- The optimal visualization
- The appropriate statistical test
- Effect size to report
- Code snippet to generate the plot

```python
from scianalist import VizGuide, recommend_plot, explain_data

# Auto-analyze your data
guide = VizGuide().analyze(df)
print(guide.questions())  # What questions can your data answer?

# Get full recommendation
rec = guide.recommend(question="Does body_mass differ across species?")
print(rec.plot_type)        # "box_violin_beeswarm"
print(rec.statistical_test) # "Kruskal-Wallis"
print(rec.python_code)      # Ready-to-run code

# Quick one-call
rec = recommend_plot(df, question="Are two variables correlated?")
```

### Decision Tree

```
Your data structure → VizGuide analyzes → recommends:

Continuous outcome, 2 groups        → Raincloud/Box+V+B + Mann-Whitney
Continuous outcome, 3+ groups       → Box+Violin+Beeswarm + Kruskal-Wallis
Paired before/after                 → Raincloud+Paired + Wilcoxon
Two continuous variables            → Scatter+Regression + Spearman
Many variables, correlation         → Pair Matrix / Split Heatmap
Time series                         → Slopegraph + Mixed-effects
Benchmarking (models × datasets)   → Critical Difference + Friedman
High-dimensional                    → Embedding Scatter + PCA/UMAP
```

## 🧑‍🔬 StatTest — Statistical Inference Chooser

**StatTest** (`scianalyst.stattest`) is a production-grade, deterministic statistical consulting engine built to the full StatTest specification: scientific question → experimental design → experimental unit → outcome type → dependence → predictors → distribution → model → diagnostics → effect size + CI → multiple testing → visualization → interpretation.

**The design and estimand come first — never “is the data normal?”**

### Mode A — Test Chooser (no data needed)

```python
import scianalyst as sa

rec = sa.stattest.recommend(
    question="Do the three treatments differ in response?",
    outcome_variable="y", outcome_type="continuous",
    predictor_variable="treatment", predictor_type="categorical",
    number_of_groups=3, independent_or_paired="independent",
    sample_size_total=60, sample_size_by_group={"A":20,"B":20,"C":20},
    experimental_unit="animal")

print(rec.primary_test)      # welch_anova
print(rec.posthoc)           # games_howell
print(rec.methods_sentence)  # manuscript-ready sentence
print(rec.to_dict())         # machine-readable JSON (§39)
print(sa.stattest.report(rec))  # full §32 markdown report
```

### Mode B — Data-aware analysis

```python
import pandas as pd

res = sa.stattest.analyze(
    df, question="Does y differ across the three groups?",
    outcome="y", predictors=["group"], subject_identifier="subject",
    outcome_type="continuous", predictor_type="categorical",
    number_of_groups=3, independent_or_paired="independent",
    experimental_unit="animal")

res["execution"]            # fitted test, effect sizes, CIs, post-hoc, diagnostics
res["report"]               # §32 manuscript-style report
```

### What it does

- **20 inferential goals** (§4) classified from the research question (deterministic parser, LLM-overridable)
- **Variable-type detector** (§5) — never from numeric storage alone
- **Modular routing engines** (§38): one-sample, two-group, multi-group, association, regression-by-outcome, contingency, rate/incidence, survival, agreement, mixed models
- **Modern defaults**: Welch t (no F-test gate, §18), normality assessed via residuals/diagnostics not Shapiro gates (§17), Fisher for sparse tables, McNemar for paired binary, FDR for many tests (§19)
- **Guardrails** (§28): pseudoreplication, technical-vs-biological replicates, tiny n, unbalanced groups, confounding, causality language, dichotomization
- **TestRegistry** (§40): 30+ methods with assumptions, effect sizes, alternatives, visualizations
- **§41 adversarial tests**: 10 case tests ensuring the engine does NOT make the classic errors
- **Code generation**: Python + R per analysis; methods-ready sentences; exact p-value reporting

### Interactive web version

Try the [StatTest wizard + 15 worked examples](https://saveenasolanki.github.io/SciAnalyst/stattest.html) — it teaches how to choose the right test with expandable worked examples (Welch default, paired ≠ independent, pseudoreplication, survival, Fisher vs χ², McNemar, FDR, Poisson, ordinal, kappa, rates, confounding).

## 🌐 Highcharts-style Chart Library (51 chart types)

Every chart type from the [Highcharts demo gallery](https://www.highcharts.com/demo/highcharts) family list is available as a `sa.hc_*` matplotlib function — same chart, publication typography, CVD-safe colours, A4-optimised, SVG/PDF/TIFF export. Gallery previews are on the [docs site](https://saveenasolanki.github.io/SciAnalyst/).

```python
import scianalyst as sa

sa.hc_sankey(["A", "A", "B"], ["X", "Y", "X"], [5, 3, 4])   # flows
sa.hc_radar(["Speed", "Power"], {"S1": [3, 4], "S2": [4, 2]})  # spiderweb
sa.save("chart.svg")
```

| Tag | Plot | Details |
|-----|------|---------|
| `sa.hc_line(...)` | Line | One or more series over x, markers + lines |
| `sa.hc_spline(...)` | Spline | Smooth cubic curve through points |
| `sa.hc_line_labels(...)` | Line + data labels | Value label above every point |
| `sa.hc_line_log(...)` | Log line | Line chart on logarithmic y-axis |
| `sa.hc_time_series(...)` | Time series | Date-formatted x-axis (month/year ticks) |
| `sa.hc_area(...)` | Area | Line with filled region below |
| `sa.hc_area_stacked(...)` | Stacked area | Cumulative series stacks |
| `sa.hc_area_percentage(...)` | 100% stacked area | Series as share of total |
| `sa.hc_area_negative(...)` | Area ± | Positive/negative split fill |
| `sa.hc_area_range(...)` | Area range | Low/high band (CI-style) |
| `sa.hc_streamgraph(...)` | Streamgraph | Centred river layout |
| `sa.hc_column(...)` | Column | Vertical bars, multi-series |
| `sa.hc_column_stacked(...)` | Stacked column | Cumulative bars |
| `sa.hc_column_grouped(...)` | Grouped column | Two series per category |
| `sa.hc_column_negative(...)` | Column ± | Diverging colours for +/− |
| `sa.hc_column_range(...)` | Column range | Floating bars (min–max) |
| `sa.hc_waterfall(...)` | Waterfall | Incremental contributions to a total |
| `sa.hc_pareto(...)` | Pareto | Descending bars + cumulative % line |
| `sa.hc_histogram(...)` | Histogram | Frequency/density histogram |
| `sa.hc_bar(...)` | Horizontal bar | Bars along y |
| `sa.hc_bar_stacked(...)` | Stacked bar | Cumulative horizontal bars |
| `sa.hc_pie(...)` | Pie | Percent-annotated wedges |
| `sa.hc_donut(...)` | Donut | Pie with hole + legend |
| `sa.hc_semi_donut(...)` | Semi donut | Half-circle donut (gauge style) |
| `sa.hc_pie_variable(...)` | Variable pie | Wedge radius ∝ value |
| `sa.hc_scatter(...)` | Scatter | Points, grouped colours, labels |
| `sa.hc_scatter_jitter(...)` | Jitter scatter | Categorical x with jitter |
| `sa.hc_bubble(...)` | Bubble | Size encodes a third variable |
| `sa.hc_packed_bubble(...)` | Packed bubble | Non-overlapping sized circles |
| `sa.hc_boxplot(...)` | Box plot | One box per group |
| `sa.hc_errorbar(...)` | Error bars | Estimate ± CI with caps |
| `sa.hc_heatmap(...)` | Heatmap | Annotated matrix + colour bar |
| `sa.hc_treemap(...)` | Treemap | Nested rectangles by value |
| `sa.hc_sunburst(...)` | Sunburst | Hierarchical ring chart |
| `sa.hc_sankey(...)` | Sankey | Flow ribbons between nodes |
| `sa.hc_chord(...)` | Chord | Relationships around a circle |
| `sa.hc_networkgraph(...)` | Network graph | Nodes on a circle with edges |
| `sa.hc_arc_diagram(...)` | Arc diagram | Curved links on a line |
| `sa.hc_funnel(...)` | Funnel | Stage widths proportional to value |
| `sa.hc_pyramid(...)` | Pyramid | Mirrored population-style bars |
| `sa.hc_radar(...)` | Radar | Spiderweb per series |
| `sa.hc_polar(...)` | Polar column | Radial bars |
| `sa.hc_gauge(...)` | Gauge | Dial with needle + thresholds |
| `sa.hc_solid_gauge(...)` | Solid gauge | Semi-circle progress arc |
| `sa.hc_bell_curve(...)` | Bell curve | Histogram + fitted normal |
| `sa.hc_xrange(...)` | X-range | Floating ranges (Gantt-style) |
| `sa.hc_timeline(...)` | Timeline | Dated events on a vertical axis |
| `sa.hc_parallel_coordinates(...)` | Parallel coords | One line per observation |
| `sa.hc_vector(...)` | Vector field | Arrows |
| `sa.hc_wind_rose(...)` | Wind rose | Polar histogram of directions |
| `sa.hc_bullet(...)` | Bullet | Target vs actual with quality ranges |
| `sa.hc_combo_column_line(...)` | Combination | Columns + overlaid trend line |
| `sa.hc_combo_multi_axes(...)` | Combination | Series on independent left/right y-axes |
| `sa.hc_combo_column_pie(...)` | Combination | Column chart with embedded donut inset |
| `sa.hc_combo_pareto(...)` | Combination | Pareto — bars + cumulative % line |
| `sa.hc_dynamic_line(...)` | Dynamic | Animated live-updating line (FuncAnimation / GIF) |
| `sa.hc_dynamic_gauge(...)` | Dynamic | Animated gauge needle (FuncAnimation / GIF) |
| `sa.hc_3d_scatter(...)` | 3D | 3D scatter by group |
| `sa.hc_3d_column(...)` | 3D | 3D column chart |
| `sa.hc_3d_line(...)` | 3D | 3D line chart |
| `sa.hc_3d_surface(...)` | 3D | 3D surface plot |
| `sa.hc_dependency_wheel(...)` | Dependency wheel | Directed circular flow between nodes |
| `sa.hc_lollipop(...)` | Lollipop | Stems with value circles |
| `sa.hc_venn(...)` | Venn | 2-way or 3-way Venn from set sizes |
| `sa.hc_neural_network(...)` | Neural network | Layered nodes + connections (model drawing) |
| `sa.hc_column_pyramid(...)` | Column pyramid | Tapered pyramid columns |
| `sa.hc_organization(...)` | Organization | Manager → employee tree with boxes |
| `sa.hc_annotated_chart(...)` | Drawing | Chart with callout arrows/annotations |
| `sa.hc_tilemap(...)` | Tilemap | Hexagon tiles coloured by value |
| `sa.hc_variwide(...)` | Variwide | Columns with width ∝ second variable |
| `sa.hc_windbarb(...)` | Windbarb | Meteorological wind barbs |

> Note: chart *types* are generic and implemented from scratch in matplotlib; no Highcharts code or assets are copied (Highcharts is a proprietary product — license at highcharts.com).
> Animated previews: `docs/gallery/hc_dynamic_line.gif` and `hc_dynamic_gauge.gif`.

## 📊 Statistics & Inference

SciAnalyst ships a full statistics layer built from three reference resources:

| Resource | What it contributes |
|----------|--------------------|
| **Methods of Statistical Inference** (decision tree) | The complete one-sample / two-sample / ANOVA / regression / categorical / survival / incidence-rate test-selection tree, with book page references |
| **Real Statistics Using Excel — Examples Workbook (Basics)** by Charles Zaiontz | Verified example datasets & numerical targets: summary statistics, Excel-compatible percentiles, ROC/AUC, diversity indices, power tables, multiple-testing corrections, outlier fences, Gamma function |
| **Decision Tree: Inferential Statistics** (A. Grosofsky, Beloit College) | Compact univariate tree: nominal / ordinal / interval-ratio × between / within subjects |

### Choose your test from the decision tree

```python
import scianalyst as sa

# One-sample problem, normal data, variance unknown → one-sample t test
rec = sa.recommend_inference(
    n_variables="one", one_sample=True, normality=True, variance_known=False)
print(rec["recommendation"]["test"])        # "One-sample t test"
print(rec["recommendation"]["assumptions"])
print(rec["recommendation"]["code"])        # scipy snippet

# Survival: several risk factors, non-Weibull → Cox PH
rec = sa.recommend_inference(n_variables="two", survival="risk_factors", weibull=False)

# Compact univariate tree (Grosofsky): 2 independent groups, non-normal
rec = sa.recommend_inference(tree="univariate", n_variables="two",
                             variable_types="one_nom_one_int",
                             samples_independent=True, normality=False)
```

### Verified real-statistics functions

Every function below is verified numerically against the Real Statistics examples workbook (see `scianalyst/tests/test_scistats.py`):

```python
s = sa.summary_stats([23, 38, 45, 21, 17, 21, 8, 61, 21, 52, 32])
# mean 30.82, median 23, skewness 0.625, kurtosis -0.547, MAD 9, ...

sa.percentile_inc(x, 0.25)          # Excel-compatible PERCENTILE.INC
sa.percentile_exc(x, 0.25)          # Excel-compatible PERCENTILE.EXC
sa.percentrank_inc(x, v)            # Excel-compatible PERCENTRANK.INC
sa.shannon_index([5, 8, 6, 2, 4])   # Shannon H' (base 10) = 0.6620
sa.brillouin_index([12, 14, 1, 2, 3])  # Brillouin H = 0.4600 (base 10)
sa.simpson_index([12, 14, 1, 2, 3])    # Simpson D = 0.3457
sa.roc_auc_from_counts(lives, dies)    # empirical ROC AUC
sa.auc_hanley_mcneil_se(auc, n1, n2)   # Hanley-McNeil SE
sa.mean_sd_fences(x, k=2.5)            # parametric outlier fences
sa.harrell_davis_quantile(x, 0.5)      # robust quantile (Harrell-Davis)
sa.huber_m_estimator(x)                # robust location
sa.tukey_biweight(x)                   # robust location
sa.power_t_test_n(power=0.8, effect_size=0.2)  # → 199 (one-sample t, α=0.05)
sa.multiple_testing_summary(pvals)     # Bonferroni / Sidák / Holm / Hochberg / BH / BY
sa.gamma_fn(0.5)                       # Γ(0.5) = 1.7725
```

> ⚠️ **Conventions**: the workbook computes Shannon & Brillouin indices in **base 10** (pass `base=math.e` for natural-log definitions); the *Power* sheet values are **one-sample / paired** t-test sample sizes; the ROC AUC uses the empirical (step) convention with FPR from cumulative survivors.

### 🧮 Interactive chooser

Try the guided [Chart Chooser & Stats Chooser](https://saveenasolanki.github.io/SciAnalyst/chooser.html) — it implements both decision trees as interactive Q&A wizards (JavaScript, no server).

**Sources & attribution:** *Methods of Statistical Inference* decision tree (page refs follow the BMJ “Statistics at Square One” style); *Real Statistics Using Excel — Examples Workbook (Basics)*, Charles Zaiontz, © 2013–2022 (https://real-statistics.com); *Decision Tree: Inferential Statistics*, Alexis Grosofsky, Ph.D., Beloit College (revised 1/09). The raw PDF/XLSX/PNG resources are not redistributed in this repository; the derived trees, examples and tests are original code.

## 📐 A4 & Publication Specs

Figures are optimised for:

| Parameter | Value |
|-----------|-------|
| Single column | 89 mm (3.5 in) |
| Double column | 183 mm (7.2 in) |
| A4 usable height | 247 mm (9.7 in) |
| Font | Arial/Helvetica, 5–7 pt |
| Resolution | 600 DPI (vector: SVG/PDF) |
| Colour | CVD-safe (Okabe-Ito, Tol, Nature, Science, Cell) |
| Palette rule | No rainbow, no red-green |

```python
# Precise A4 layout
fig, axes = sa.multipanel(rows=2, cols=3, width=183, height=247)

# Save in any format
sa.save("figure.svg")   # SVG with editable fonts
sa.save("figure.pdf")   # Vector PDF
sa.save("figure.tiff")  # 600 DPI TIFF for journals
```

## 📦 Installation

```bash
pip install scianalyst

# With full scientific stack
pip install "scianalyst[full]"
```

## 📚 Citation

```bibtex
@software{scianalyst2026,
  title = {SciAnalyst: Scientific Visualization and Analysis},
  year = {2026},
  url = {https://github.com/saveena97/scianalyst}
}
```

---

<div align="center">
Made with ❤️ for open science
</div>
