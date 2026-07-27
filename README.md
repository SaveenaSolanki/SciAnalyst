<div align="center">

# 🧪 SciAnalyst

**Scientific visualization, statistical analysis & adversarial guardrails — one `import` away.**

[![PyPI](https://img.shields.io/badge/pypi-v0.2.0-blue?logo=pypi&logoColor=white&style=flat-square)](https://pypi.org/project/scianalyst/)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white&style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![CI](https://img.shields.io/github/actions/workflow/status/saveena97/scianalyst/ci.yml?logo=github&style=flat-square)](https://github.com/saveena97/scianalyst/actions)
[![Docs](https://img.shields.io/badge/docs-scianalyst.dev-green?logo=readthedocs&style=flat-square)](https://scianalyst.readthedocs.io)

**Create visually stunning, statistically rigorous figures with minimal code.**
Built on matplotlib · seaborn compatible · Adobe Illustrator ready · adversarial by design

---

</div>

## ✨ Why SciAnalyst?

SciAnalyst is not just a plotting library. It is an **adversarial scientific-analysis system** that:

| Capability | What it does |
|------------|-------------|
| 🎨 **40+ publication plot types** | From rainclouds to Circos, split heatmaps to causal DAGs |
| 🧪 **Built-in statistical testing** | Wilcoxon, Friedman, Nemenyi, bootstrap CIs, effect sizes |
| 🛡️ **Adversarial guardrails** | 36 tests that catch pseudoreplication, causal overreach, missing assumptions |
| 📐 **A4-optimised layouts** | Single/double column, 600 DPI, SVG with editable fonts |
| 🎭 **Colour-blind safe** | Okabe-Ito, Tol, Crameri scientific maps — zero rainbow |
| 🔬 **Domain-aware** | ML benchmarks, omics, clinical, drug discovery — understands your experiment |

## ⚡ Quick Start

```python
import scianalyst as sa

# Load data
df = sa.load_dataset("penguins")

# One line → publication figure
sa.raincloud(data=df, x="species", y="body_mass_g")
sa.save("figure.svg")  # SVG with editable fonts, 600 DPI
```

## 📊 Gallery

| Plot | Code |
|------|------|
| **Raincloud + paired lines** | `sa.raincloud(data, x, y, paired=True)` |
| **Split-triangle heatmap** | `sa.split_heatmap(data, upper="pearson", lower="spearman")` |
| **Critical difference diagram** | `sa.critical_difference(ranks)` |
| **Perturbation State Compass** | `sa.state_compass(disease, healthy, drug_a, drug_b, combo)` |
| **Effect-size bubble heatmap** | `sa.bubble_heatmap(data, effect_col="d", p_col="p_value")` |
| **Win–tie–loss matrix** | `sa.win_tie_loss(results)` |
| **Bump chart** | `sa.bump_chart(data, ranks)` |
| **Embedding + marginals** | `sa.embedding_scatter(X, y, marginal="density")` |
| **Multi-panel layout** | `sa.multipanel(rows=2, cols=3)` |

## 🛡️ Adversarial Guardrails

SciAnalyst's analysis pipeline includes **three independent auditing agents** that challenge every statistical decision:

```
statistician → statistical_auditor (APPROVE/REVISE/REJECT)
figure_generator → figure_critic (quality audit)
scientific_writer → final_judge (coherence check)
```

**Never publish p-values from pseudoreplicated folds again.**

## 📐 Installation

```bash
pip install scianalyst
# or for full scientific stack:
pip install "scianalyst[full]"
```

## 📖 Documentation

Full documentation: [scianalyst.readthedocs.io](https://scianalyst.readthedocs.io)

- [Plot gallery](https://scianalyst.readthedocs.io/en/latest/gallery/)
- [API reference](https://scianalyst.readthedocs.io/en/latest/api/)
- [Statistical guide](https://scianalyst.readthedocs.io/en/latest/statistics/)
- [Adversarial tests](https://scianalyst.readthedocs.io/en/latest/guardrails/)

## 📄 License

MIT © Saveena
