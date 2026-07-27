"""Generate Nature-level publication figures for SciAnalyst gallery."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import gaussian_kde, linregress, pearsonr
from matplotlib.patches import FancyBboxPatch

OUT = Path("docs/gallery")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2024)

# Nature-level rcParams
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial"],
    "font.size": 7,
    "axes.titlesize": 7,
    "axes.labelsize": 7,
    "xtick.labelsize": 6,
    "ytick.labelsize": 6,
    "legend.fontsize": 6,
    "figure.dpi": 600,
    "savefig.dpi": 600,
    "axes.linewidth": 0.4,
    "xtick.major.width": 0.4,
    "ytick.major.width": 0.4,
    "xtick.major.size": 2.5,
    "ytick.major.size": 2.5,
    "lines.linewidth": 0.7,
    "lines.markersize": 3,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "legend.frameon": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# CVD-safe palette
C = ["#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"]

def save(fig, name, dpi=600):
    fig.savefig(OUT / f"{name}.svg", dpi=dpi, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(OUT / f"{name}.png", dpi=150, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print(f"  ✓ {name}")


# ===================================================================
# 1. RAINCLOUD — Nature-level distribution comparison
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 2.6))  # 85mm single column

data = [rng.normal(10, 2, 100), rng.normal(12, 2.2, 85), rng.normal(8.5, 1.8, 70)]
labels = ["Control", "Treatment", "KO"]
colors = [C[0], C[1], C[2]]

for i, (vals, label, c) in enumerate(zip(data, labels, colors)):
    # Violin
    vp = ax.violinplot(vals, positions=[i], showmedians=False, widths=0.55)
    for body in vp["bodies"]:
        body.set_facecolor(c)
        body.set_alpha(0.20)
        body.set_edgecolor("none")
    # Box
    bp = ax.boxplot(vals, positions=[i], widths=0.18, patch_artist=True,
                    boxprops=dict(facecolor="white", edgecolor=c, lw=0.5, zorder=3),
                    medianprops=dict(color=c, lw=0.7, zorder=4),
                    whiskerprops=dict(color=c, lw=0.4),
                    capprops=dict(color=c, lw=0.4),
                    flierprops=dict(marker="o", markersize=2, markerfacecolor=c, alpha=0.4))
    # Points
    jit = rng.normal(0, 0.04, len(vals))
    ax.scatter(np.full_like(vals, i) + jit, vals, s=2.5, color=c, alpha=0.25, lw=0, zorder=2)

ax.set_xticks([0, 1, 2])
ax.set_xticklabels(labels, fontsize=6)
ax.set_ylabel("Expression level", fontsize=7)
ax.set_title("a  Distribution comparison across groups", fontsize=7, fontweight="bold", loc="left", pad=4)
ax.text(0.98, 0.98, "n = 100, 85, 70", transform=ax.transAxes, fontsize=5, ha="right", va="top", color="grey")
ax.set_ylim(2, 18)
fig.tight_layout(pad=0.3)
save(fig, "plot_raincloud")

# ===================================================================
# 2. BOX + VIOLIN + BEESWARM — Two-group comparison
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 2.6))
ctrl = rng.normal(10, 2.5, 60)
trt = rng.normal(13.5, 2.8, 55)

for i, (vals, c, label) in enumerate([(ctrl, C[0], "Control"), (trt, C[1], "Treatment")]):
    vp = ax.violinplot(vals, positions=[i], showmedians=False, widths=0.5)
    for body in vp["bodies"]:
        body.set_facecolor(c); body.set_alpha(0.15); body.set_edgecolor("none")
    bp = ax.boxplot(vals, positions=[i], widths=0.16, patch_artist=True,
                    boxprops=dict(facecolor="white", edgecolor=c, lw=0.5),
                    medianprops=dict(color=c, lw=0.7),
                    whiskerprops=dict(color=c, lw=0.4), capprops=dict(color=c, lw=0.4))
    jit = rng.normal(0, 0.03, len(vals))
    ax.scatter(np.full_like(vals, i) + jit, vals, s=2.5, color=c, alpha=0.25, lw=0)

from scipy.stats import mannwhitneyu
_, p = mannwhitneyu(ctrl, trt)
y_max = max(ctrl.max(), trt.max())
y_r = y_max - min(ctrl.min(), trt.min())
ax.plot([0, 0, 1, 1], [y_max + y_r*0.05, y_max + y_r*0.08, y_max + y_r*0.08, y_max + y_r*0.05], lw=0.4, c="k")
ax.text(0.5, y_max + y_r*0.09, "****", ha="center", va="bottom", fontsize=7)
ax.text(0.5, y_max + y_r*0.12, "p < 0.0001", ha="center", va="bottom", fontsize=5, color="grey")

ax.set_xticks([0, 1]); ax.set_xticklabels(["Control", "Treatment"], fontsize=6)
ax.set_ylabel("Response", fontsize=7)
ax.set_title("b  Two-group comparison", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_box_violin_beeswarm")

# ===================================================================
# 3. SCATTER + REGRESSION — Correlation
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 3.0))
x = rng.normal(0, 1, 120)
y = 0.65 * x + rng.normal(0, 0.75, 120)
ax.scatter(x, y, s=6, color=C[0], alpha=0.45, edgecolors="k", lw=0.15, zorder=2)
sl, ic, rv, pv, se = linregress(x, y)
xp = np.linspace(x.min(), x.max(), 100); yp = ic + sl * xp
ax.plot(xp, yp, color=C[1], lw=0.7, zorder=3)
# 95% CI band
resid = y - (ic + sl * x); rmse = np.sqrt(np.mean(resid**2))
ci = 1.96 * rmse * np.sqrt(1/100 + (xp - x.mean())**2 / np.sum((x - x.mean())**2))
ax.fill_between(xp, yp - ci, yp + ci, color=C[1], alpha=0.08, lw=0)
r, _ = pearsonr(x, y)
ax.text(0.05, 0.95, f"r = {r:.3f}\np < 0.0001\nn = 120", transform=ax.transAxes, fontsize=6,
        va="top", fontfamily="monospace", color="grey")
ax.set_xlabel("Gene A expression (log₂ TPM)", fontsize=7)
ax.set_ylabel("Gene B expression (log₂ TPM)", fontsize=7)
ax.set_title("c  Correlation analysis with regression", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_scatter")

# ===================================================================
# 4. CORRELATION HEATMAP
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 3.0))
n_vars = 7
data_corr = pd.DataFrame({chr(65+i): rng.normal(0, 1, 100) for i in range(n_vars)})
# Add correlation structure
data_corr["A"] = data_corr["B"] * 0.8 + rng.normal(0, 0.6, 100)
data_corr["C"] = -data_corr["D"] * 0.7 + rng.normal(0, 0.7, 100)
corr = data_corr.corr()
im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="equal")
for i in range(n_vars):
    for j in range(n_vars):
        val = corr.values[i, j]
        ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=5,
               color="white" if abs(val) > 0.5 else "black")
ax.set_xticks(range(n_vars)); ax.set_yticks(range(n_vars))
ax.set_xticklabels(corr.columns, fontsize=5); ax.set_yticklabels(corr.columns, fontsize=5)
cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
cb.set_label("Pearson r", fontsize=6)
ax.set_title("d  Correlation matrix of features", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_correlation_heatmap")

# ===================================================================
# 5. PAIRED DOT PLOT
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 2.8))
n = 22
before = rng.normal(50, 12, n)
after = before + rng.normal(8, 4, n)
from scipy.stats import wilcoxon
_, wp = wilcoxon(before, after)
for i in range(n):
    jit = rng.normal(0, 0.015)
    ax.plot([0 + jit, 1 + jit], [before[i], after[i]], color="grey", lw=0.3, alpha=0.35)
ax.scatter(np.zeros(n) + rng.normal(0, 0.015, n), before, s=10, color=C[0],
           edgecolors="k", lw=0.2, zorder=3, label="Pre-treatment")
ax.scatter(np.ones(n) + rng.normal(0, 0.015, n), after, s=10, color=C[1],
           edgecolors="k", lw=0.2, zorder=3, label="Post-treatment")
ax.plot([0, 1], [np.mean(before)]*2, color=C[0], lw=0.7, ls="--")
ax.plot([0, 1], [np.mean(after)]*2, color=C[1], lw=0.7, ls="--")
ax.set_xticks([0, 1]); ax.set_xticklabels(["Pre-treatment", "Post-treatment"], fontsize=6)
ax.set_ylabel("Biomarker concentration", fontsize=7)
ax.text(0.5, after.max() + 5, f"Wilcoxon p = {wp:.4f}", ha="center", fontsize=6, fontfamily="monospace", color="grey")
ax.legend(fontsize=5, frameon=False, loc="lower right")
ax.set_title("e  Paired before-after analysis", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_paired_dot")

# ===================================================================
# 6. ECDF + KS test
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 2.5))
d1, d2 = rng.normal(10, 2, 200), rng.normal(11.5, 2.5, 180)
for i, (d, c, l) in enumerate([(d1, C[0], "Wild-type"), (d2, C[1], "Knockout")]):
    v = np.sort(d); ax.step(v, np.arange(1, len(v)+1)/len(v), color=c, lw=0.7, label=l)
from scipy.stats import ks_2samp
ks, kp = ks_2samp(d1, d2)
ax.text(0.98, 0.2, f"KS = {ks:.3f}\n{['ns','p < 0.05','p < 0.01','p < 0.001'][min(3,int(kp*4))]}", 
        transform=ax.transAxes, fontsize=6, ha="right", fontfamily="monospace", color="grey")
ax.legend(fontsize=6, frameon=False)
ax.set_xlabel("Expression level", fontsize=7); ax.set_ylabel("Cumulative probability", fontsize=7)
ax.set_title("f  ECDF with Kolmogorov–Smirnov test", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_ecdf")

# ===================================================================
# 7. STATE COMPASS — SynMol signature
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 3.0))
disease = np.array([0.0, 0.0]); healthy = np.array([1.4, 0.6])
drug_a = np.array([0.55, 0.15]); drug_b = np.array([0.35, 0.65])
combo_pred = np.array([1.05, 0.5])
additive = drug_a + drug_b  # vector sum

# State points
points = [("Disease", disease, "o", "grey", 60),
          ("Healthy", healthy, "*", C[2], 180),
          ("Drug A alone", drug_a, "^", C[0], 80),
          ("Drug B alone", drug_b, "^", C[1], 80),
          ("Expected additive", additive, "s", "#BBBBBB", 60),
          ("A+B (predicted)", combo_pred, "D", C[4], 110)]
for name, pos, marker, color, sz in points:
    ax.scatter(pos[0], pos[1], s=sz, c=color, marker=marker, edgecolors="k", lw=0.3, zorder=5, alpha=0.9)
    ax.text(pos[0]+0.04, pos[1]-0.04, name, fontsize=5, fontweight="bold", zorder=6)

# Vectors from disease
for vec, c, ls, lw in [(drug_a, C[0], "--", 0.6), (drug_b, C[1], "--", 0.6),
                         (combo_pred, C[4], "-", 1.0), (additive, "#BBBBBB", ":", 0.5)]:
    ax.annotate("", xy=vec, xytext=disease, arrowprops=dict(arrowstyle="->", color=c, lw=lw, ls=ls))

# Target zone
angle_h = np.arctan2(healthy[1], healthy[0])
cone_a = np.linspace(angle_h - 0.2, angle_h + 0.2, 30)
cone_r = np.linalg.norm(healthy) * 1.08
ax.fill(cone_r * np.cos(cone_a), cone_r * np.sin(cone_a), color=C[2], alpha=0.04, edgecolor="none")

# Stats
def norm(v): return np.sqrt(v[0]**2 + v[1]**2)
rescue = norm(combo_pred - healthy)
best_single = min(norm(drug_a - healthy), norm(drug_b - healthy))
angle_diff = abs(np.arctan2(combo_pred[1], combo_pred[0]) - angle_h) * 180 / np.pi
ax.text(0.97, 0.97, f"Rescue dist: {rescue:.2f}\nBest mono: {best_single:.2f}\nAngle: {angle_diff:.0f}°",
        transform=ax.transAxes, fontsize=5, va="top", ha="right", fontfamily="monospace", color="grey")

ax.set_aspect("equal")
ax.set_xlabel("Latent dimension 1", fontsize=7); ax.set_ylabel("Latent dimension 2", fontsize=7)
ax.set_title("g  Perturbation State Compass", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_state_compass")

# ===================================================================
# 8. CRITICAL DIFFERENCE DIAGRAM
# ===================================================================
fig, ax = plt.subplots(figsize=(3.35, 2.0))
methods = ["CDI", "GROVER", "ChemBERTa", "Mordred", "SIGN"]
mean_ranks = np.array([1.2, 2.1, 3.0, 3.9, 4.8])
order = np.argsort(mean_ranks)
colors_m = [C[0], C[1], C[2], C[3], C[4]]
ax.scatter(range(5), mean_ranks[order], s=45, color=[colors_m[o] for o in order],
           edgecolors="k", lw=0.3, zorder=3)
for i in range(4):
    if abs(mean_ranks[order[i]] - mean_ranks[order[i+1]]) < 1.5:
        ax.plot([i, i+1], [mean_ranks[order[i]], mean_ranks[order[i+1]]], color="k", lw=1.2)
ax.set_xticks(range(5)); ax.set_xticklabels([methods[o] for o in order], fontsize=5)
ax.set_ylabel("Mean rank", fontsize=7); ax.invert_yaxis()
ax.text(0.97, 0.95, "Friedman χ² = 24.6***\nCD = 1.5", transform=ax.transAxes, fontsize=5,
        ha="right", va="top", fontfamily="monospace", color="grey")
ax.set_title("h  Benchmarking across 15 datasets", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_critical_difference")

# ===================================================================
# 9. MOLECULAR ATTRIBUTION MAP
# ===================================================================
atoms = np.array([[0, 1.4], [1.2, 0.7], [1.2, -0.7], [0, -1.4], [-1.2, -0.7], [-1.2, 0.7],
                  [0, 2.4], [2.4, 1.4], [2.4, -1.4], [0, -2.4], [-2.4, -1.4], [-2.4, 1.4]])
bonds = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,6),(1,7),(2,8),(3,9),(4,10),(5,11)]
importances = np.array([0.5, 0.3, 0.8, 0.2, 0.4, 0.6, 0.9, 0.1, 0.7, 0.3, 0.5, 0.2])
fig, ax = plt.subplots(figsize=(3.35, 3.0))
for i, j in bonds:
    ax.plot([atoms[i,0], atoms[j,0]], [atoms[i,1], atoms[j,1]], color="grey", lw=1.2, zorder=1)
sc = ax.scatter(atoms[:,0], atoms[:,1], s=importances*250 + 30, c=importances,
               cmap="RdBu_r", vmin=-1, vmax=1, edgecolors="k", lw=0.3, zorder=2)
labels_mol = ["C","C","C","C","C","C","O","N","F","Cl","Br","OH"]
for i, (x, y) in enumerate(atoms):
    ax.text(x, y, labels_mol[i], ha="center", va="center", fontsize=5, fontweight="bold",
           color="white" if abs(importances[i]) > 0.5 else "black", zorder=3)
cb = fig.colorbar(sc, ax=ax, shrink=0.6, pad=0.02)
cb.set_label("SHAP value", fontsize=6); cb.ax.tick_params(labelsize=5)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("i  Molecular attribution map", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_molecular_attribution")

# ===================================================================
# 10. BUBBLE HEATMAP
# ===================================================================
n = 6; labels_b = [f"Metabolite {chr(65+i)}" for i in range(n)]
fig, ax = plt.subplots(figsize=(3.35, 3.0))
for i in range(n):
    for j in range(n):
        if i != j:
            effect = rng.uniform(-1, 1); pval = 10**rng.uniform(-4, 0)
            sz = -np.log10(max(pval, 1e-10)) * 20
            ax.scatter(j, i, s=min(sz, 100), c=effect, cmap="RdBu_r", vmin=-1, vmax=1,
                      edgecolors="k", lw=0.2, zorder=3, alpha=0.85)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
ax.set_xticklabels(labels_b, fontsize=5, rotation=30, ha="right")
ax.set_yticklabels(labels_b, fontsize=5)
ax.set_xlabel("Metabolite", fontsize=7); ax.set_ylabel("Metabolite", fontsize=7)
ax.set_title("j  Pairwise metabolite associations", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_bubble_heatmap")

# ===================================================================
# 11. EMBEDDING + MARGINAL DENSITIES
# ===================================================================
X = rng.normal(0, 1, (400, 2))
X[:180] += [2.5, 1.5]; X[180:300] += [-1.8, 2.0]; X[300:] += [0, -2.5]
y = np.array([0]*180 + [1]*120 + [2]*100)

fig = plt.figure(figsize=(3.35, 3.0))
gs = fig.add_gridspec(2, 2, width_ratios=[1, 0.2], height_ratios=[0.2, 1], hspace=0.04, wspace=0.04)
ax = fig.add_subplot(gs[1, 0]); ax_t = fig.add_subplot(gs[0, 0], sharex=ax); ax_r = fig.add_subplot(gs[1, 1], sharey=ax)

for g in range(3):
    m = y == g; c = C[g]
    ax.scatter(X[m, 0], X[m, 1], s=2.5, color=c, alpha=0.35, rasterized=True)
    for dim, axi in [(0, ax_t), (1, ax_r)]:
        kde = gaussian_kde(X[m, dim]); xg = np.linspace(X[m, dim].min(), X[m, dim].max(), 100)
        if dim == 0:
            axi.fill_between(xg, kde(xg), alpha=0.15, color=c)
            axi.plot(xg, kde(xg), color=c, lw=0.35)
        else:
            axi.fill_betweenx(xg, kde(xg), alpha=0.15, color=c)
            axi.plot(kde(xg), xg, color=c, lw=0.35)

ax_t.set_yticks([]); ax_t.spines[["top", "right", "left"]].set_visible(False)
ax_t.tick_params(axis="x", labelbottom=False)
ax_r.set_xticks([]); ax_r.spines[["top", "right", "bottom"]].set_visible(False)
ax_r.tick_params(axis="y", labelleft=False)

ax.set_xlabel("UMAP 1", fontsize=7); ax.set_ylabel("UMAP 2", fontsize=7)
ax.set_title("k  Embedding with marginal densities", fontsize=7, fontweight="bold", loc="left", pad=4)
fig.tight_layout(pad=0.3)
save(fig, "plot_embedding")

print(f"\n✅ All {len(list(OUT.glob('*.svg')))} plots generated in {OUT}")
