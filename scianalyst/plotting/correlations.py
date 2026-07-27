"""Correlation and complementarity visualisations."""

from __future__ import annotations
import numpy as np, pandas as pd
from scipy.stats import pearsonr, spearmanr, linregress
import matplotlib.pyplot as plt
import seaborn as sns
from .style import OKABE_ITO

def scatter_regression(data, x=None, y=None, hue=None, ax=None):
    if ax is None: ax = plt.gca()
    ax.scatter(data[x], data[y], s=10, color=OKABE_ITO[0], alpha=0.5, edgecolors="k", lw=0.2)
    sl, ic, *_ = linregress(data[x].dropna(), data[y].dropna())
    xl = np.array([data[x].min(), data[x].max()])
    ax.plot(xl, ic+sl*xl, color=OKABE_ITO[1], lw=0.8)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def correlation_heatmap(data, method="pearson", ax=None):
    if ax is None: ax = plt.gca()
    corr = data.select_dtypes(include=[np.number]).corr(method=method)
    sns.heatmap(corr, ax=ax, cmap="RdBu_r", vmin=-1, vmax=1, cbar_kws={"shrink":0.6})
    return ax

def split_heatmap(data, upper="pearson", lower="spearman", ax=None):
    """Split-triangle dual heatmap: upper=one metric, lower=another."""
    if ax is None: ax = plt.gca()
    num = data.select_dtypes(include=[np.number])
    corr_u = num.corr(method=upper).values
    corr_l = num.corr(method=lower).values
    k = len(num.columns)
    mat = np.zeros((k, k))
    mat[np.triu(np.ones((k,k),bool),1)] = corr_u[np.triu(np.ones((k,k),bool),1)]
    mat[np.tril(np.ones((k,k),bool),-1)] = corr_l[np.tril(np.ones((k,k),bool),-1)]
    np.fill_diagonal(mat, 1)
    im = ax.imshow(mat, cmap="RdBu_r", vmin=-1, vmax=1, aspect="equal")
    labels = num.columns
    ax.set_xticks(range(k)); ax.set_yticks(range(k))
    ax.set_xticklabels(labels, fontsize=5, rotation=90); ax.set_yticklabels(labels, fontsize=5)
    for i in range(k): ax.plot([i-0.5,i+0.5],[i-0.5,i+0.5],"k-",lw=0.3)
    return ax

def bubble_heatmap(data, effect_col=None, p_col=None, ax=None):
    """Bubble heatmap: colour=effect, size=significance."""
    if ax is None: ax = plt.gca()
    import warnings; warnings.filterwarnings("ignore")
    for i in range(len(data)):
        for j in range(len(data.columns)):
            if i != j:
                x, y, e, p = i, j, getattr(data, effect_col).iloc[i] if effect_col else 0.5, 0.05
                if p_col: p = getattr(data, p_col).iloc[i] if hasattr(data, p_col) else 0.1
                sz = -np.log10(max(p, 1e-10)) * 20
                ax.scatter(j, i, s=min(sz, 100), c=e, cmap="RdBu_r", vmin=-1, vmax=1,
                          edgecolors="k", lw=0.2, zorder=3)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def pair_matrix(data, vars=None, ax=None):
    """Pair matrix: upper=r, diag=density, lower=scatter."""
    if vars is None: vars = data.select_dtypes(include=[np.number]).columns[:6]
    nv = len(vars)
    fig, axes = plt.subplots(nv, nv, figsize=(89*nv/25.4, 89*nv/25.4))
    for i in range(nv):
        for j in range(nv):
            ax = axes[i,j]
            if i == j:
                ax.hist(data[vars[i]].dropna(), bins="fd", density=1, color=OKABE_ITO[0], alpha=0.5, edgecolor="k", lw=0.2)
            elif i < j:
                r, p = pearsonr(data[vars[i]].dropna(), data[vars[j]].dropna())
                ax.text(0.5, 0.5, f"r={r:.2f}", ha="center", va="center", fontsize=6, transform=ax.transAxes)
            else:
                ax.scatter(data[vars[j]], data[vars[i]], s=3, color=OKABE_ITO[0], alpha=0.3, rasterized=True)
            if i < nv-1: ax.set_xticks([])
            else: ax.set_xlabel(vars[j], fontsize=5)
            if j > 0: ax.set_yticks([])
            else: ax.set_ylabel(vars[i], fontsize=5)
            ax.spines[["top","right"]].set_visible(False)
    plt.tight_layout()
    return axes
