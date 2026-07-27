"""Generate individual example scripts per plot type (matching cnsplots structure)."""
import os

EXAMPLES_DIR = "examples"
os.makedirs(f"{EXAMPLES_DIR}/figures", exist_ok=True)

EXAMPLES = {
    "figure_setup.py": '''"""
Figure Setup — SciAnalyst publication configuration.

This example demonstrates how to configure the figure environment
for Nature/Science/Cell-style publication figures.
"""
import scianalyst as sa

# Set publication style
sa.set_palette("nature")  # or "science", "cell", "okabe_ito"

# Create figure with precise mm dimensions
fig, ax = sa.figure(width=89, height=60)  # single column

# Or use the multi-panel layout
fig, axes = sa.multipanel(rows=2, cols=3, width=183, height=247)
# Panel labels (A), (B), (C)... are added automatically

# Customize per-panel
for i, ax in enumerate(axes):
    ax.set_title(f"Panel {chr(65+i)}", fontsize=8, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)

# Save in publication formats
sa.save("figures/figure_setup.svg")   # Vector with editable fonts
sa.save("figures/figure_setup.pdf")   # Vector PDF
sa.save("figures/figure_setup.png")   # High-res PNG
''',

    "raincloud.py": '''"""
Raincloud Plot — violin + box + individual points + optional paired lines.

Best for: Full distribution comparison across groups.
Statistical test: Mann-Whitney U (2 groups) or Kruskal-Wallis (3+).
"""
import numpy as np, pandas as pd
import scianalyst as sa

df = sa.load_dataset("penguins").dropna()

# Basic raincloud
sa.figure(89, 65)
sa.raincloud(data=df, x="species", y="body_mass_g")
sa.save("figures/raincloud.svg")
''',

    "boxplot.py": '''"""
Box + Violin + Beeswarm — Publication-ready group comparison.

Best for: Comparing distributions across 2-6 groups.
Shows: Full density (violin), quartiles (box), all points (beeswarm).
"""
import numpy as np, pandas as pd
import scianalyst as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 65)
sa.box_violin_beeswarm(data=df, x="species", y="body_mass_g")
sa.save("figures/boxplot.svg")
''',

    "scatterplot.py": '''"""
Scatter + Regression — Correlation analysis with confidence band.

Best for: Two continuous variables.
Statistical test: Pearson or Spearman correlation.
"""
import numpy as np, pandas as pd
import scianalyst as sa

# Simulate correlated data
rng = np.random.default_rng(42)
df = pd.DataFrame({
    "Feature_A": rng.normal(0, 1, 200),
    "Feature_B": rng.normal(0, 1, 200) * 0.7 + rng.normal(0, 0.7, 200),
})
sa.figure(89, 65)
sa.scatter_regression(data=df, x="Feature_A", y="Feature_B")
sa.save("figures/scatterplot.svg")
''',

    "heatmapplot.py": '''"""
Heatmap & Split-Triangle Heatmap — Correlation structure visualisation.

Best for: Many variables, correlation/complementarity analysis.
The split-triangle variant shows two metrics (upper/lower) simultaneously.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
df = pd.DataFrame({chr(65+i): rng.normal(0, 1, 100) for i in range(8)})

# Standard correlation heatmap
sa.figure(89, 80)
sa.correlation_heatmap(data=df)
sa.save("figures/heatmap.svg")

# Split-triangle (upper=Pearson, lower=Spearman)
sa.figure(89, 80)
sa.split_heatmap(data=df, upper="pearson", lower="spearman")
sa.save("figures/split_heatmap.svg")
''',

    "pairedplot.py": '''"""
Paired Dot Plot — Before/after with individual trajectories.

Best for: Paired/matched data (same subjects, two timepoints).
Statistical test: Wilcoxon signed-rank test.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
n = 25
df = pd.DataFrame({
    "subject": np.repeat(range(n), 2),
    "time": ["Before"] * n + ["After"] * n,
    "value": np.concatenate([rng.normal(10, 3, n), rng.normal(10, 3, n) + rng.normal(2, 0.8, n)]),
})
sa.figure(89, 65)
sa.paired_dot(data=df, x="time", y="value", subject="subject")
sa.save("figures/pairedplot.svg")
''',

    "ecdf.py": '''"""
ECDF — Empirical Cumulative Distribution Function.

Best for: Comparing distributions without KDE assumptions.
Statistical test: Kolmogorov-Smirnov test.
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 60)
sa.ecdf(data=df, x="body_mass_g", hue="species")
sa.save("figures/ecdf.svg")
''',

    "ridgeline.py": '''"""
Ridgeline / Joyplot — Many distributions stacked vertically.

Best for: Comparing 3+ distributions with minimal overlap.
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 65)
sa.ridgeline(data=df, x="body_mass_g", y="species")
sa.save("figures/ridgeline.svg")
''',

    "dumbbell.py": '''"""
Dumbbell Plot — Paired comparison with before/after per item.

Best for: Showing individual changes across 10-50 items.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
n = 15
df = pd.DataFrame({
    "item": [f"DS{i+1}" for i in range(n)],
    "before": rng.uniform(0.5, 0.85, n),
    "after": lambda: None,
})
# Fill after
vals_b = rng.uniform(0.5, 0.85, n)
vals_a = vals_b + rng.uniform(-0.03, 0.12, n)
df_long = pd.melt(pd.DataFrame({"item": [f"DS{i+1}" for i in range(n)], "before": vals_b, "after": vals_a}),
                  id_vars=["item"], var_name="time", value_name="score")
sa.figure(89, 80)
import matplotlib.pyplot as plt
fig, ax = plt.gcf(), plt.gca()
for i in range(n):
    ax.plot([vals_b[i], vals_a[i]], [i, i], color="grey", lw=1.2)
    ax.scatter(vals_b[i], i, s=25, color="#E69F00", edgecolors="k", lw=0.3, zorder=3)
    ax.scatter(vals_a[i], i, s=25, color="#56B4E9", edgecolors="k", lw=0.3, zorder=3)
ax.set_yticks(range(n))
ax.set_yticklabels([f"DS{i+1}" for i in range(n)], fontsize=6)
ax.invert_yaxis()
ax.spines[["top", "right"]].set_visible(False)
sa.save("figures/dumbbell.svg")
''',

    "bumpchart.py": '''"""
Bump Chart — Rank evolution across conditions.

Best for: Benchmarking models/methods across datasets.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
methods = ["CDI", "GROVER", "ChemBERTa", "Mordred", "SIGN"]
n_ds = 8
ranks = np.zeros((n_ds, 5))
for ds in range(n_ds):
    scores = np.array([0.85, 0.82, 0.78, 0.75, 0.72]) + rng.normal(0, 0.03, 5)
    ranks[ds] = np.argsort(np.argsort(-scores)) + 1
sa.figure(89, 65)
import matplotlib.pyplot as plt
fig, ax = plt.gcf(), plt.gca()
colors = ["#E69F00", "#56B4E9", "#009E73", "#CC6677", "#88CCEE"]
for mi in range(5):
    ax.plot(range(n_ds), ranks[:, mi], color=colors[mi], lw=0.8, marker="o", ms=3, label=methods[mi])
ax.set_xticks(range(n_ds))
ax.set_xticklabels([f"D{ds+1}" for ds in range(n_ds)], fontsize=6)
ax.set_ylim(5.5, 0.5)
ax.legend(fontsize=6, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
sa.save("figures/bumpchart.svg")
''',

    "state_compass.py": '''"""
Perturbation State Compass — SynMol signature plot.

Shows disease → drug A → drug B → combination state → healthy target
in latent space geometry.
"""
import numpy as np
import scianalist as sa

state = {
    "disease": np.array([0.0, 0.0]),
    "healthy": np.array([1.5, 0.6]),
    "drug_a": np.array([0.6, 0.1]),
    "drug_b": np.array([0.4, 0.7]),
    "combo_pred": np.array([1.1, 0.5]),
}
sa.figure(89, 80)
sa.state_compass(state["disease"], state["healthy"], state["drug_a"], state["drug_b"], state["combo_pred"])
sa.save("figures/state_compass.svg")
''',

    "multipanel.py": '''"""
Multi-Panel Figure — Complex layouts with auto-labelling.

Best for: Combining multiple related plots into a publication figure.
"""
import numpy as np, pandas as pd
import scianalist as sa
import matplotlib.pyplot as plt
import seaborn as sns

df = sa.load_dataset("penguins").dropna()

# Create 2x2 multi-panel figure
fig, axes = sa.multipanel(rows=2, cols=2, width=183, height=140)

# Panel A: Raincloud
sa.raincloud(data=df, x="species", y="body_mass_g", ax=axes[0])
axes[0].set_title("A. Body mass distribution", fontsize=7, loc="left")

# Panel B: Scatter
sns.scatterplot(data=df, x="bill_length_mm", y="bill_depth_mm", hue="species",
                ax=axes[1], alpha=0.6, s=10)
axes[1].spines[["top", "right"]].set_visible(False)
axes[1].legend(fontsize=5, frameon=False)
axes[1].set_title("B. Bill dimensions", fontsize=7, loc="left")

# Panel C: Box plot
sns.boxplot(data=df, x="species", y="flipper_length_mm", ax=axes[2],
           palette=["#E69F00", "#56B4E9", "#009E73"])
axes[2].spines[["top", "right"]].set_visible(False)
axes[2].set_title("C. Flipper length", fontsize=7, loc="left")

# Panel D: Violin
sns.violinplot(data=df, x="species", y="body_mass_g", ax=axes[3],
              palette=["#E69F00", "#56B4E9", "#009E73"])
axes[3].spines[["top", "right"]].set_visible(False)
axes[3].set_title("D. Body mass — violin", fontsize=7, loc="left")

sa.save("figures/multipanel.svg")
print("Multi-panel figure saved to figures/multipanel.svg")
''',

    "viz_guide.py": '''"""
Viz Guide — Intelligent chart chooser.

SciAnalyst automatically analyses your data structure and recommends
the optimal plot + statistical test + effect size.
"""
import scianalist as sa

# Load any dataset
df = sa.load_dataset("penguins")

# Get auto-recommendation
rec = sa.recommend_plot(df, question="Compare groups")
print(f"Recommended plot: {rec.plot_type}")
print(f"Statistical test: {rec.statistical_test}")
print(f"Effect size: {rec.effect_size}")
print(f"Code: {rec.python_code}")

# Or use the interactive guide
guide = sa.VizGuide().analyze(df)
print(f"\\nAnswerable questions: {len(guide.questions())}")
for q in guide.questions()[:3]:
    print(f"  - {q}")
''',

    "doctor.py": '''"""
BioPlot Doctor — Diagnose common plotting mistakes.

SciAnalyst checks your data for 15 common errors that lead to
biologically misleading figures (bar chart abuse, pseudoreplication,
missing error bar definitions, etc.)
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()

# Check for potential issues
issues = sa.diagnose(df, question="Compare groups", plot_type="bar")
print(f"Found {len(issues)} potential issues:")
for issue in issues:
    print(f"  [{issue['severity']}] {issue['issue']}")
    print(f"    Fix: {issue['fix']}")

# Or check a specific biological problem
problem = sa.find_problem("Does this drug combination work better than alone?")
print(f"\\nMatched problem: {problem.problem_statement}")
print(f"Recommended: {problem.recommended_plot}")
print(f"Statistical test: {problem.statistical_test}")
''',
}

for fname, content in EXAMPLES.items():
    path = os.path.join(EXAMPLES_DIR, fname)
    with open(path, "w") as f:
        f.write(content)
    print(f"  {path}")

print(f"\n{len(EXAMPLES)} example scripts written to {EXAMPLES_DIR}/")
