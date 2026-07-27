# Script to generate all gallery images and build documentation
# Run: python scripts/generate_gallery.py

import os, sys, numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scianalyst as sa

OUT = "docs/source/_static/gallery"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(42)

def save(name):
    path = os.path.join(OUT, name)
    sa.save(path)
    plt.close()
    print(f"  {name}")
    return path

# ===== 1. DISTRIBUTIONS =====
df = sa.load_dataset("penguins")
df = df.dropna(subset=[c for c in df.columns if c not in ["sex", "island"]])
rng = np.random.default_rng(42)
sa.raincloud(data=df, x="species", y="body_mass_g")
save("plot_raincloud.svg")

sa.half_violin(data=df, x="species", y="body_mass_g")
save("plot_half_violin.svg")

sa.ridgeline(data=df, x="body_mass_g", y="species")
save("plot_ridgeline.svg")

sa.ecdf(data=df, x="body_mass_g", hue="species")
save("plot_ecdf.svg")

sa.boxen(data=df, x="species", y="body_mass_g")
save("plot_boxen.svg")

sa.mirrored_density(rng.normal(10,2,100), rng.normal(12,2,80), labels=["Ctrl","Trt"])
save("plot_mirrored_density.svg")

sa.distribution_histogram(data=df, x="body_mass_g")
save("plot_histogram.svg")

# ===== 2. COMPARISONS =====
df_paired = pd.DataFrame({
    "subject": np.repeat(range(20), 2),
    "time": ["Before"]*20 + ["After"]*20,
    "value": rng.normal(10,3,20).tolist() + (rng.normal(10,3,20)+2).tolist(),
})
sa.paired_dot(data=df_paired, x="time", y="value", subject="subject")
save("plot_paired_dot.svg")

df_dumb = pd.DataFrame({
    "pair": [f"Item{i}" for i in range(10)],
    "before": rng.uniform(0.5, 0.8, 10),
    "after": rng.uniform(0.5, 0.8, 10) + rng.uniform(0, 0.1, 10),
})
# Convert to long format
df_dumb_long = pd.melt(df_dumb, id_vars=["pair"], var_name="condition", value_name="score")
# For dumbbell we need wide format, use our custom approach
fig, ax = plt.subplots(figsize=(89/25.4, 80/25.4))
for i, row in df_dumb.iterrows():
    ax.plot([row["before"], row["after"]], [i, i], color="grey", lw=1.5)
    ax.scatter(row["before"], i, s=25, color="#E69F00", edgecolors="k", lw=0.3, zorder=3)
    ax.scatter(row["after"], i, s=25, color="#56B4E9", edgecolors="k", lw=0.3, zorder=3)
ax.set_yticks(range(len(df_dumb))); ax.set_yticklabels(df_dumb["pair"], fontsize=6)
ax.spines[["top","right"]].set_visible(False); ax.invert_yaxis()
sa.save(os.path.join(OUT, "plot_dumbbell.svg")); plt.close()
print("  plot_dumbbell.svg")

sa.box_violin_beeswarm(data=df, x="species", y="body_mass_g")
save("plot_box_violin_beeswarm.svg")

# Slopegraph
df_slope = pd.DataFrame({
    "subject": np.repeat(range(10), 2),
    "time": np.tile(["2020", "2024"], 10),
    "score": rng.normal(0.7, 0.1, 20),
})
sa.slopegraph(data=df_slope, x="time", y="score", subject="subject")
save("plot_slopegraph.svg")

# Bump chart
ranks_data = pd.DataFrame({
    "method": np.tile(["CDI","GROVER","ChemBERTa","Mordred"], 5),
    "dataset": np.repeat([f"D{i}" for i in range(5)], 4),
    "rank": np.random.default_rng(42).integers(1, 5, 20),
})
# Group by dataset and rank
ranks_data = ranks_data.sort_values(["dataset", "rank"])
fig, ax = plt.subplots(figsize=(89/25.4, 80/25.4))
for m in ranks_data["method"].unique():
    md = ranks_data[ranks_data["method"]==m].sort_values("dataset")
    ax.plot(range(len(md)), md["rank"].values, color=["#E69F00","#56B4E9","#009E73","#0072B2"][["CDI","GROVER","ChemBERTa","Mordred"].index(m)],
            lw=0.8, marker="o", ms=3, label=m)
ax.invert_yaxis(); ax.set_xticks(range(5)); ax.set_xticklabels([f"D{i}" for i in range(5)], fontsize=6)
ax.legend(fontsize=6, frameon=False); ax.spines[["top","right"]].set_visible(False)
sa.save(os.path.join(OUT, "plot_bump_chart.svg")); plt.close()
print("  plot_bump_chart.svg")

# ===== 3. CORRELATIONS =====
df_corr = pd.DataFrame({chr(65+i): rng.normal(0,1,100) for i in range(8)})
sa.scatter_regression(data=df_corr, x="A", y="B")
save("plot_scatter.svg")

sa.correlation_heatmap(data=df_corr)
save("plot_correlation_heatmap.svg")

sa.split_heatmap(data=df_corr, upper="pearson", lower="spearman")
save("plot_split_heatmap.svg")

# Bubble heatmap
n = 8
effect_data = pd.DataFrame(rng.uniform(-1, 1, (n, n)), columns=[f"V{i}" for i in range(n)])
effect_data["effect"] = rng.uniform(-1, 1, n)
effect_data["p"] = rng.uniform(0.001, 0.1, n)
fig, ax = plt.subplots(figsize=(89/25.4, 85/25.4))
for i in range(n):
    for j in range(n):
        if i != j:
            e = effect_data.iloc[i, j] if j < n else 0.5
            sz = -np.log10(max(0.001, 0.01 + rng.random()*0.09)) * 15
            ax.scatter(j, i, s=min(sz, 80), c=effect_data.iloc[i, j] if j < n else 0.5,
                      cmap="RdBu_r", vmin=-1, vmax=1, edgecolors="k", lw=0.2, zorder=3)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.spines[["top","right"]].set_visible(False)
sa.save(os.path.join(OUT, "plot_bubble_heatmap.svg")); plt.close()
print("  plot_bubble_heatmap.svg")

sa.pair_matrix(data=df_corr, vars=["A","B","C","D"])
plt.savefig(os.path.join(OUT, "plot_pair_matrix.svg"), dpi=600, bbox_inches="tight")
plt.close()
print("  plot_pair_matrix.svg")

# ===== 4. BENCHMARKING =====
sa.critical_difference(np.array([1.5, 2.1, 3.8, 4.2, 5.0]), ["CDI","GROVER","ChemBERTa","Mordred","Signaturizer"])
save("plot_critical_difference.svg")

# Win-tie-loss
wins = rng.integers(0, 15, (5,5))
np.fill_diagonal(wins, 0)
fig, ax = plt.subplots(figsize=(89/25.4, 85/25.4))
im = ax.imshow(wins, cmap="viridis", aspect="equal")
for i in range(5):
    for j in range(5):
        if i != j:
            ax.text(j, i, str(wins[i,j]), ha="center", va="center", fontsize=6,
                   color="white" if wins[i,j] > 8 else "black")
ax.set_xticks(range(5)); ax.set_yticks(range(5))
ax.set_xticklabels(["CDI","GROVER","ChemBERTa","Mordred","SIGN"], fontsize=5, rotation=45)
ax.set_yticklabels(["CDI","GROVER","ChemBERTa","Mordred","SIGN"], fontsize=5)
sa.save(os.path.join(OUT, "plot_win_tie_loss.svg")); plt.close()
print("  plot_win_tie_loss.svg")

# Performance landscape
x = rng.uniform(0,1,50); y = rng.uniform(0,1,50); z = x*0.3 + y*0.3 + rng.normal(0,0.05,50)
fig, ax = plt.subplots(figsize=(89/25.4, 80/25.4))
sc = ax.scatter(x, y, c=z, s=30, edgecolors="k", lw=0.3, cmap="viridis")
plt.colorbar(sc, ax=ax, shrink=0.6)
ax.set_xlabel("Complexity"); ax.set_ylabel("Diversity")
ax.spines[["top","right"]].set_visible(False)
sa.save(os.path.join(OUT, "plot_performance_landscape.svg")); plt.close()
print("  plot_performance_landscape.svg")

# ===== 5. ADVANCED =====
# State Compass
disease = np.array([0.,0.]); healthy = np.array([1.2,0.8])
drug_a = np.array([0.5,0.1]); drug_b = np.array([0.3,0.6])
combo = np.array([0.85,0.62])
sa.state_compass(disease, healthy, drug_a, drug_b, combo)
save("plot_state_compass.svg")

# Embedding scatter
X = rng.normal(0,1,(300,2)); X[:150] += [2,1]; X[150:250] += [-1.5,1.5]
y = np.array([0]*150 + [1]*100 + [2]*50)
sa.embedding_scatter(X, y=y, marginal="density")
save("plot_embedding.svg")

# Circular heatmap
values = [rng.uniform(0,1,16) for _ in range(4)]
sa.circular_heatmap(values)
save("plot_circular_heatmap.svg")

# UpSet
sets = {"Set_A": set(rng.choice(50, 20, replace=False)),
        "Set_B": set(rng.choice(50, 15, replace=False)),
        "Set_C": set(rng.choice(50, 18, replace=False))}
sa.upset_plot(sets, max_intersections=8)
save("plot_upset.svg")

# Sankey
sa.sankey_flow(["Input", "SCA1", "SCA2", "SEA", "CDI"], [3, 4, 5, 3, 2])
save("plot_sankey.svg")

# Molecular attribution
atoms = rng.normal(0, 1.5, (8, 2))
bonds = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,6),(1,7)]
importances = rng.uniform(-1, 1, 8)
sa.molecular_attribution(atoms, bonds, importances)
save("plot_molecular_attribution.svg")

print(f"\nAll {sum(1 for f in os.listdir(OUT) if f.endswith('.svg'))} plots saved to {OUT}/")
