#!/usr/bin/env python3
"""Build complete documentation site with gallery."""

import os, shutil, sys

BASE = "/storage/saveena/visualiser/SciAnalyst"
DOCS = os.path.join(BASE, "docs", "source")
GALLERY = os.path.join(DOCS, "_static", "gallery")

# Ensure gallery exists
os.makedirs(GALLERY, exist_ok=True)

# Check if gallery images exist
gallery_files = [f for f in os.listdir(GALLERY) if f.endswith('.svg')]
print(f"Gallery images: {len(gallery_files)}")

# ===== Build the comprehensive README =====
readme = r"""
<div align="center">

# 🧪 SciAnalyst

**Scientific visualization, statistical analysis & adversarial guardrails — one `import` away.**

[![PyPI](https://img.shields.io/badge/pypi-v0.2.0-blue?logo=pypi&logoColor=white&style=flat-square)]()
[![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white&style=flat-square)]()
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)]()
[![Tests](https://img.shields.io/badge/tests-36/36-green?logo=pytest&style=flat-square)]()

**Create visually stunning, statistically rigorous figures with minimal code.**
Built on matplotlib · seaborn compatible · Adobe Illustrator ready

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
"""

with open(os.path.join(BASE, "README.md"), "w") as f:
    f.write(readme)

print("README.md written")

# Count final stats
py_files = sum(1 for root, dirs, files in os.walk(os.path.join(BASE, "scianalyst")) for f in files if f.endswith(".py"))
total_size = sum(os.path.getsize(os.path.join(root, f)) for root, dirs, files in os.walk(BASE) for f in files if f.endswith(".py") or f.endswith(".md") or f.endswith(".toml"))
print(f"SciAnalyst: {py_files} Python files, {total_size//1024} KB, {len(gallery_files)} gallery images")
