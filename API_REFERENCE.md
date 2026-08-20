# SciAnalyst v0.2.0 — Complete API Reference

**43 public functions** across 6 categories + 4 data analysis modules.

---

## 📐 Layout & Export (5 functions)

---

### `figure(width=89, height=60, color_cycle=None)`
Create a single-panel figure at publication dimensions.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `width` | int | 89 | Width in mm (89=single col, 120=1.5 col, 183=double col) |
| `height` | int | 60 | Height in mm (max 247 for A4) |
| `color_cycle` | str/list | None | Palette name or list of hex colours |

**Returns:** `(fig, ax)`

```python
fig, ax = sa.figure(89, 70)
ax.plot([1, 2, 3], [1, 4, 9])
sa.save("plot.svg")
```

---

### `multipanel(rows=1, cols=1, width=183, height=247, panel_labels=True, palette=None)`
Multi-panel figure grid with auto (A), (B), (C) labels.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `rows` | int | 1 | Number of rows |
| `cols` | int | 1 | Number of columns |
| `width` | int | 183 | Total width in mm (default = double column) |
| `height` | int | 247 | Total height in mm (default = A4 full) |
| `panel_labels` | bool | True | Auto-add bold (A), (B)... labels |
| `palette` | str | None | Colour palette name |

**Returns:** `(fig, list_of_axes)`

```python
fig, axes = sa.multipanel(2, 2, 183, 140)
sa.raincloud(data, x="species", y="value", ax=axes[0])
sa.scatter_regression(data, x="x", y="y", ax=axes[1])
sa.save("figure.svg")
```

---

### `save(path, dpi=600, fig=None)`
Save figure at publication quality. Detects format from extension.

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `path` | str | — | Output path (.svg, .pdf, .png, .tiff) |
| `dpi` | int | 600 | Resolution for raster formats |
| `fig` | Figure | None | Figure to save (uses current if None) |

**SVG:** Editable fonts, vector perfect  
**PDF:** Vector for submission  
**PNG:** 300 DPI raster  
**TIFF:** 600 DPI LZW-compressed for journals  

```python
sa.save("figure.svg")
sa.save("figure.pdf")
sa.save("figure.png", dpi=300)
```

---

### `reset()`
Clear figure state tracker. Call between independent figure generations.

---

## 📊 Plot Types — Distribution (7 functions)

---

### `raincloud(data, x, y, hue=None, paired=False, ax=None)`
Violin + box + swarm + optional paired lines. Best single-distribution display.

| Param | Type | Description |
|-------|------|-------------|
| `data` | pd.DataFrame | Input data |
| `x` | str | Grouping column |
| `y` | str | Continuous outcome column |
| `paired` | bool | Connect paired points across groups |
| `ax` | Axes | Matplotlib axes (creates one if None) |

**Statistical test:** Mann-Whitney U (2 groups) / Kruskal-Wallis (3+)  
**Effect size:** Cohen's d (normal) / rank-biserial r (non-normal)  
**Use when:** Comparing distributions across groups, n < 10 per group

```python
sa.raincloud(data, x="species", y="body_mass_g", paired=True)
```

---

### `half_violin(data, x=None, y=None, ax=None)`
Mirrored half-violin for two-group comparison.

**Use when:** Two groups, clean side-by-side density comparison.

---

### `ridgeline(data, x, y, ax=None)`
Stacked densities (joyplot). Many distributions in vertical stack.

**Use when:** 3+ groups, showing distribution shape changes across ordered categories.

---

### `ecdf(data, x, hue=None, ax=None)`
Empirical cumulative distribution function.

**Statistical test:** Kolmogorov-Smirnov test  
**Use when:** Comparing distributions without KDE assumptions. Best for large n.

---

### `boxen(data, x, y, ax=None)`
Letter-value (boxen) plot — extended box plot for large datasets.

**Use when:** n > 1000 per group, need more quantile information than a box plot.

---

### `mirrored_density(data1, data2, labels=None, ax=None)`
Two densities mirrored across the x-axis.

**Use when:** Direct two-group comparison where the full distribution shape matters.

---

### `distribution_histogram(data, x, bins="fd", ax=None)`
Histogram with data-driven binning (Freedman-Diaconis rule).

**Use when:** Single distribution inspection, n > 20.

---

## 📊 Plot Types — Comparison (5 functions)

---

### `box_violin_beeswarm(data, x, y, hue=None, ax=None)`
Full comparison: violin density + box quartiles + all individual points.

**Statistical test:** Mann-Whitney U (2 groups) / Kruskal-Wallis (3+)  
**Use when:** Standard group comparison for publication.

```python
sa.box_violin_beeswarm(data, x="treatment", y="response")
```

---

### `paired_dot(data, x, y, subject, ax=None)`
Before/after with individual subject trajectories connected.

**Statistical test:** Wilcoxon signed-rank test  
**Use when:** Paired/matched data (same subject, two conditions).

```python
sa.paired_dot(data, x="time", y="value", subject="patient_id")
```

---

### `dumbbell(data, pairs_col, value_col, group_col, ax=None)`
Before/after per item. Each item is one row with two connected dots.

**Use when:** 10-50 items, showing direction + magnitude of change.

---

### `slopegraph(data, x, y, subject, ax=None)`
Individual trajectories over time or ordered conditions.

**Use when:** 10-30 subjects, 2-4 timepoints, showing individual paths.

---

### `bump_chart(data, time_col, rank_col, id_col, ax=None)`
Rank evolution across conditions. Lines track each entity's rank.

**Use when:** Benchmarking, showing which method is consistently best.

---

## 📊 Plot Types — Correlation (5 functions)

---

### `scatter_regression(data, x, y, hue=None, ax=None)`
Scatter + linear regression line + 95% confidence band.

| Param | Type | Description |
|-------|------|-------------|
| `data` | pd.DataFrame | Input data |
| `x` | str | X-axis column |
| `y` | str | Y-axis column |

**Statistical test:** Pearson r (normal) / Spearman ρ (non-normal)  
**Effect size:** r with 95% bootstrap CI  
**Use when:** Two continuous variables, checking relationship.

```python
sa.scatter_regression(data, x="predicted", y="observed")
```

---

### `correlation_heatmap(data, method="pearson", ax=None)`
Full correlation matrix heatmap with annotated r values.

**Use when:** 4-15 variables, overview of correlation structure.

---

### `split_heatmap(data, upper="pearson", lower="spearman", ax=None)`
Split-triangle: upper triangle = one metric, lower = another.

**Use when:** Comparing two correlation types (e.g., Pearson vs Spearman, or correlation vs mutual information).

```python
sa.split_heatmap(data, upper="pearson", lower="spearman")
```

---

### `bubble_heatmap(data, effect_col, p_col, ax=None)`
Colour = effect size, size = significance (-log10 p).

**Use when:** Many pairwise comparisons, encoding two dimensions simultaneously.

---

### `pair_matrix(data, vars=None, ax=None)`
Upper = r value, diagonal = density, lower = scatter + regression.

**Use when:** 3-8 variables, complete pairwise overview.

---

## 📊 Plot Types — Benchmarking (4 functions)

---

### `critical_difference(ranks, labels=None, ax=None)`
Critical difference diagram (Friedman + Nemenyi post-hoc).

| Param | Type | Description |
|-------|------|-------------|
| `ranks` | array | Mean ranks per model/method |
| `labels` | list | Method names |

**Statistical test:** Friedman test + Nemenyi post-hoc  
**Effect size:** Kendall's W  
**Use when:** Comparing 3+ methods across multiple datasets (paired).

```python
sa.critical_difference(np.array([1.5, 2.1, 3.8]), ["CDI", "GROVER", "ChemBERTa"])
```

---

### `win_tie_loss(matrix, row_labels=None, col_labels=None, ax=None)`
Head-to-head win/tie/loss matrix with colour intensity.

**Use when:** Showing which method beats which across all pairwise comparisons.

---

### `rank_heatmap(data, ax=None)`
Rank heatmap showing relative ranking across conditions.

**Use when:** Many methods × many datasets, quick ranking overview.

---

### `performance_landscape(x, y, z, ax=None)`
X = complexity, Y = diversity, colour = performance.

**Use when:** Showing how performance depends on two continuous properties.

---

## 🌟 Advanced Plot Types (7 functions)

---

### `state_compass(disease, healthy, drug_a, drug_b, combo_pred, combo_obs=None, additive_exp=None, ax=None)`
**SynMol signature plot.** Perturbation State Compass showing disease rescue geometry.

| Param | Type | Description |
|-------|------|-------------|
| `disease` | array[2] | Disease state coordinates |
| `healthy` | array[2] | Healthy/therapeutic target |
| `drug_a` | array[2] | Drug A perturbation vector |
| `drug_b` | array[2] | Drug B perturbation vector |
| `combo_pred` | array[2] | Predicted combination state |
| `combo_obs` | array[2], optional | Measured combination state |
| `additive_exp` | array[2], optional | Expected additive state |

**Geometry:** Rescue distance, angle to healthy, excess over additivity  
**Use when:** Showing whether combination therapy rescues disease state.

```python
sa.state_compass(
    disease=np.array([0,0]), healthy=np.array([1.5,0.6]),
    drug_a=np.array([0.6,0.1]), drug_b=np.array([0.4,0.7]),
    combo_pred=np.array([1.1,0.5])
)
```

---

### `embedding_scatter(X, y=None, marginal="density", ax=None)`
Embedding scatter with marginal KDE densities (top + right).

**Use when:** PCA/UMAP/t-SNE visualisation with group structure.

---

### `circular_heatmap(values, ring_labels=None, ax=None)`
Nested concentric rings of data (polar).

**Use when:** Multi-metric performance overview across categories.

---

### `upset_plot(sets, max_intersections=10, ax=None)`
Set intersection visualisation. Scales to any number of sets.

**Use when:** >3 sets, better than Venn diagrams.

---

### `sankey_flow(stages, widths, ax=None)`
Information/contribution flow between stages.

**Use when:** Showing modality contribution, data flow through pipeline.

---

### `evidence_network(edges, node_labels, ax=None)`
Confidence-weighted knowledge graph. Edge width = confidence, colour = support/contradict.

**Use when:** KG reasoning, hypothesis evidence mapping.

---

### `molecular_attribution(atoms, bonds, importances, ax=None)`
Molecular structure with atom-level importance (SHAP/attention).

**Use when:** Explainability for molecular property prediction models.

---

## 🧭 Viz Guide — Chart Chooser & Doctor (6 functions)

---

### `VizGuide()`
Interactive chart chooser. Analyze your data, get recommendations.

```python
guide = sa.VizGuide().analyze(df)
guide.questions()       # → ["What questions can your data answer?"]
guide.recommend()       # → PlotRecommendation with plot + stats + code
```

---

### `recommend_plot(data=None, question="", outcome="", group="")`
One-call recommendation.

| Param | Type | Description |
|-------|------|-------------|
| `data` | DataFrame, optional | Your dataset |
| `question` | str | Biological question |

**Returns:** `PlotRecommendation` with plot_type, statistical_test, effect_size, assumptions, code_example

```python
rec = sa.recommend_plot(df, question="Compare groups")
print(rec.plot_type)        # "box_violin_beeswarm"
print(rec.statistical_test) # "Kruskal-Wallis (3+ groups) or Mann-Whitney U (2 groups)"
print(rec.python_code)      # "sa.box_violin_beeswarm(data, x=..., y=...)"
```

---

### `explain_data(data)`
Complete data profile with recommendations.

**Returns:** dict with shape, variable_types, answerable_questions, recommended_analyses

```python
profile = sa.explain_data(df)
for q in profile["answerable_questions"]:
    print(q)
```

---

### `diagnose(data, question="", plot_type="")`
Check for 15 common plotting errors.

**Returns:** list of dicts with severity, issue, fix

```python
issues = sa.diagnose(df, plot_type="bar")
for issue in issues:
    print(f"[{issue['severity']}] {issue['fix']}")
```

---

### `find_problem(question)`
Match natural language to biological problem.

**Returns:** `BioProblem` with problem_statement, recommended_plot, statistical_test, code_example

```python
prob = sa.find_problem("Does this drug combination work?")
print(prob.recommended_plot)  # "State Compass + Synergy Landscape"
```

---

### `plot_decision_tree()`
Complete decision tree as structured dict.

**Returns:** dict with 8 categories, each containing sub_questions, data_needed, recommended, stats

---

## 📦 Data & Utilities (5 functions)

---

### `load_dataset(name)`
Load built-in example dataset.

| Name | Rows | Description |
|------|------|-------------|
| `penguins` | 344 | Palmer Archipelago penguin measurements |
| `tips` | 244 | Restaurant tipping data |
| `iris` | 150 | Fisher's iris flower measurements |
| `flights` | 144 | Monthly airline passengers |
| `fmri` | 1064 | fMRI brain activity data |

```python
df = sa.load_dataset("penguins")
```

---

### `list_datasets()`
List all available datasets with descriptions.

**Returns:** dict of name → description

---

### `set_palette(name)`
Set global colour palette.

| Palette | Type | Max colours |
|---------|------|-------------|
| `okabe_ito` | qualitative, CVD-safe | 8 |
| `tol_bright` | qualitative, CVD-safe | 7 |
| `tol_vibrant` | qualitative, CVD-safe | 7 |
| `nature` | qualitative | 10 |
| `science` | qualitative | 10 |
| `cell` | qualitative | 10 |

```python
sa.set_palette("nature")   # switch to Nature-style colours
sa.set_palette("okabe_ito") # back to CVD-safe default
```

---

### `COLORS`
Dict of named colours: RED, BLUE, GREEN, PURPLE, ORANGE, YELLOW, BROWN, PINK, GREY, BLACK, WHITE.

```python
color = sa.COLORS["BLUE"]  # "#377EB8"
```

---

### `.PlotRecommendation`
A dataclass returned by `recommend_plot()` containing:

| Field | Type | Description |
|-------|------|-------------|
| `plot_type` | str | Recommended plot function name |
| `plot_name` | str | Human-readable plot name |
| `description` | str | What the plot shows |
| `statistical_test` | str | Recommended test |
| `effect_size` | str | Effect size metric |
| `assumptions` | list[str] | Statistical assumptions |
| `alternatives` | list[str] | Alternative plot types |
| `python_code` | str | Ready-to-run code example |

---

## 🛡️ Dataset Profiles & Constants

| Object | Type | Description |
|--------|------|-------------|
| `COMMON_ERRORS` | list[PlotError] | 15 documented plotting errors with fixes |
| `BIO_PROBLEMS` | list[BioProblem] | 10 biological problems → solutions |
| `DATA_PATTERNS` | list[DataToPlot] | 13 data structure → plot mappings |

---

## 📋 CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `scianalyst inspect <file>` | Profile dataset structure | `scianalyst inspect data.csv` |
| `scianalyst guide <file>` | Recommend plots + stats | `scianalyst guide data.csv` |
| `scianalyst diagnose <file>` | Check for common errors | `scianalyst diagnose data.csv` |
| `scianalyst ask <question>` | Find the right analysis | `scianalyst ask "drug combination"` |
| `scianalyst plot <file> <type>` | Generate publication figure | `scianalyst plot data.csv raincloud --x group --y value` |
| `scianalyst gallery` | List all plot types | `scianalyst gallery` |
| `scianalyst errors` | Show common mistakes | `scianalyst errors` |
| `scianalyst info` | System overview | `scianalyst info` |
| `scianalyst version` | Show version | `scianalyst version` |

## 🌐 SciAnalyst chart Chart Library (`sc_*`)

51 matplotlib equivalents of the Chart demo families. All functions
return the matplotlib Axes; use `sa.figure(...)` + `sa.save(...)` for
publication output. Gallery: `docs/gallery/sc_*.svg`.

**Line:** `sc_line(data, x, y, series=None)`, `sc_spline(...)`,
`sc_line_labels(...)`, `sc_line_log(...)`, `sc_time_series(data, date_col, value_col, series=None)`

**Area:** `sc_area(...)`, `sc_area_stacked(...)`, `sc_area_percentage(...)`,
`sc_area_negative(...)`, `sc_area_range(x, low, high)`, `sc_streamgraph(...)`

**Column:** `sc_column(...)`, `sc_column_stacked(...)`, `sc_column_grouped(data, x, group, y)`,
`sc_column_negative(...)`, `sc_column_range(low, high, labels=None)`,
`sc_waterfall(stages, values, total_label="Total")`, `sc_pareto(data, x, y)`,
`sc_histogram(data, x=None, bins="fd")`

**Bar:** `sc_bar(...)`, `sc_bar_stacked(...)`

**Pie:** `sc_pie(labels, values)`, `sc_donut(labels, values, inner_ratio=0.62)`,
`sc_semi_donut(labels, values)`, `sc_pie_variable(labels, values)`

**Scatter/Bubble:** `sc_scatter(x, y, groups=None, labels=None)`,
`sc_scatter_jitter(x, y, groups=None)`, `sc_bubble(x, y, size, groups=None)`,
`sc_packed_bubble(values, labels=None)`

**Box/Error:** `sc_boxplot(data, x, y)`, `sc_errorbar(x, mean, ci_low, ci_high)`

**Heatmap/Tree:** `sc_heatmap(matrix, x_labels, y_labels)`, `sc_treemap(labels, values)`,
`sc_sunburst(labels, values)`

**Network/Flow:** `sc_sankey(sources, targets, values)`, `sc_chord(sources, targets, values)`,
`sc_networkgraph(edges)`, `sc_arc_diagram(sources, targets, values)`

**Funnel/Other:** `sc_funnel(stages, values)`, `sc_pyramid(stages, values)`,
`sc_radar(categories, series)`, `sc_polar(categories, values)`,
`sc_gauge(value, min_v, max_v)`, `sc_solid_gauge(value, min_v, max_v)`,
`sc_bell_curve(data, x=None)`, `sc_xrange(start, end, labels=None)`,
`sc_timeline(events, dates)`, `sc_parallel_coordinates(data, vars=None, group=None)`,
`sc_vector(x, y, u, v)`, `sc_wind_rose(directions, speeds)`, `sc_bullet(actual, target, ranges)`

Regenerate gallery previews: `python scripts/generate_charts_gallery.py` (51/51).

### Extended families (combinations, dynamic, 3D, networks, more)

**Combinations:** `sc_combo_column_line(categories, column_values, line_values)`,
`sc_combo_multi_axes(x, series_dict)`, `sc_combo_column_pie(categories, column_values, pie_labels, pie_values)`,
`sc_combo_pareto(categories, values)`

**Dynamic (return matplotlib.animation.FuncAnimation):**
`sc_dynamic_line(frames, interval_ms=300)`, `sc_dynamic_gauge(frames, min_v, max_v)`
— save with `anim.save("live.gif", writer="pillow")`; previews in `docs/gallery/*.gif`.

**3D (mpl_toolkits.mplot3d):** `sc_3d_scatter(x, y, z, groups=None)`,
`sc_3d_column(categories, values)`, `sc_3d_line(x, y, z)`, `sc_3d_surface(X, Y, Z)`

**Networks & more:** `sc_dependency_wheel(sources, targets, values)`,
`sc_lollipop(x, y)`, `sc_venn(sets, labels=None)` (2-way `{A,B,AB}` or 3-way
`{A,B,C,AB,AC,BC,ABC}`), `sc_neural_network(layers, connections=None)`,
`sc_column_pyramid(categories, values)`, `sc_organization(pairs)`,
`sc_annotated_chart(data, x, y, annotations)`, `sc_tilemap(matrix, labels, shape="hex")`,
`sc_variwide(categories, values, widths)`, `sc_windbarb(x, y, direction, speed)`

Regenerate gallery previews: `python scripts/generate_charts_gallery.py` (72/72).

## 🧪 Classic datasets

`sa.list_datasets()` and `sa.load_dataset(name)` — bundled CSV datasets (offline-safe):
iris, tips, mpg, penguins, diamonds, planets, geyser, anscombe, exercise, flights, fmri.

## 📐 MATLAB-class charts (`sc_`)

`sc_loglog`, `sc_semilogx`, `sc_semilogy`, `sc_fplot(fun, xmin, xmax)`,
`sc_fplot3(fun, tmin, tmax)`, `sc_stairs`, `sc_stackplot`, `sc_spy(matrix)`,
`sc_ribbon(x, y1, y2)`, `sc_plotyy(x, y1, y2)`, `sc_stem(x, y)`.

## 📦 Plotting-library signature charts

Seaborn: `slib_relplot`, `slib_pairplot`, `slib_boxplot`, `slib_heatmap`,
`slib_countplot`, `slib_kdeplot`. Matplotlib: `mlib_scatter`, `mlib_histogram`,
`mlib_errorbar`, `mlib_multiline`. Plotly: `plib_scatter_trend`, `plib_bubble`,
`plib_line`. Bokeh: `kblib_circle_glyph`, `kblib_overlaid_hist`. Altair:
`alib_bar_encoding`, `alib_scatter_encoding`.

## 🎯 Correlation, clustering, contour, surface & directional charts

Correlation & clustering: `sc_corr_circle(loadings, var_labels)`, `sc_dendrogram(X, labels, method='ward')`.
Contour & surface: `sc_contour`, `sc_contourf`, `sc_contour3`, `sc_surf`, `sc_surfl`,
`sc_mesh`, `sc_meshc`, `sc_meshz`, `sc_fcontour(fun, xmin,xmax,ymin,ymax)`, `sc_pcolor`.
Directional & vector: `sc_quiver3`, `sc_compass(u,v)`, `sc_feather(u,v)`, `sc_polarscatter`,
`sc_polarhistogram`, `sc_fpolarplot(fun)`.
Distribution & discrete: `sc_histogram2`, `sc_binscatter`, `sc_swarmchart`, `sc_stem3`.
Shapes & animation: `sc_fill(x,y)`, `sc_comet` (FuncAnimation/GIF), `sc_comet3`.
