"""Distribution visualisations."""
from __future__ import annotations
import numpy as np

from scipy import stats as sp_stats
import matplotlib.pyplot as plt
import seaborn as sns
from .style import OKABE_ITO

def raincloud(data, x=None, y=None, hue=None, paired=False, ax=None):
    """Raincloud plot: violin + box + swarm + optional paired lines.
    
    Parameters
    ----------
    data : pd.DataFrame
    x, y, hue : str
        Column names.
    paired : bool
        If True, connect paired points across the two groups.
    ax : plt.Axes, optional
    """
    if ax is None: ax = plt.gca()
    if y and data[y].isna().any():
        data = data.dropna(subset=[y])
    if len(data) == 0: return ax
    # Violin - handle palette count
    uk = data[x].nunique() if x else 1
    pal = OKABE_ITO[:uk] if uk <= len(OKABE_ITO) else OKABE_ITO * (uk // len(OKABE_ITO) + 1)
    sns.violinplot(data=data, x=x, y=y, ax=ax, inner=None, palette=pal, alpha=0.3, hue=x, legend=False)
    # Box
    sns.boxplot(data=data, x=x, y=y, ax=ax, width=0.15, hue=x, legend=False,
                boxprops={"facecolor":"w","edgecolor":"k","lw":0.5},
                medianprops={"color":"k","lw":0.8}, whiskerprops={"color":"k","lw":0.5})
    # Swarm
    sns.stripplot(data=data, x=x, y=y, ax=ax, size=2, palette="dark:k", alpha=0.4, jitter=0.12, hue=x, legend=False)
    # Paired lines
    if paired and hue and hue in data.columns:
        groups = data[hue].unique()
        if len(groups) == 2:
            g1 = data[data[hue]==groups[0]].reset_index(drop=True)
            g2 = data[data[hue]==groups[1]].reset_index(drop=True)
            for i in range(min(len(g1), len(g2))):
                ax.plot([0,1], [g1.loc[i, y], g2.loc[i, y]], color="grey", lw=0.3, alpha=0.3)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def half_violin(data, x=None, y=None, ax=None):
    if ax is None: ax = plt.gca()
    groups = data[x].unique() if x else ["Data"]
    for i, g in enumerate(groups):
        subset = data[data[x]==g] if x else data
        vals = subset[y].dropna().values
        if len(vals) < 3: continue
        kde = sp_stats.gaussian_kde(vals)
        xg = np.linspace(vals.min(), vals.max(), 200)
        d = kde(xg)
        if i == 0: ax.fill_between(xg, 0, d, color=OKABE_ITO[0], alpha=0.4)
        else: ax.fill_between(xg, 0, -d, color=OKABE_ITO[1], alpha=0.4)
    ax.axhline(0, color="k", lw=0.3)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def ridgeline(data, x=None, y=None, ax=None):
    if ax is None: ax = plt.gca()
    if x: data = data.dropna(subset=[x])
    if len(data) == 0: return ax
    groups = data[y].unique() if y else ["Data"]
    for i, g in enumerate(groups):
        subset = data[data[y]==g] if y else data
        vals = subset[x].dropna().values
        if len(vals) < 3: continue
        kde = sp_stats.gaussian_kde(vals)
        xg = np.linspace(vals.min(), vals.max(), 200)
        d = kde(xg)
        offset = i * 0.03
        ax.fill_between(xg, d+offset, offset, color=OKABE_ITO[i%8], alpha=0.5)
        ax.plot(xg, d+offset, color=OKABE_ITO[i%8], lw=0.5)
    ax.set_yticks([])
    ax.spines[["top","right"]].set_visible(False)
    return ax

def ecdf(data, x=None, hue=None, ax=None):
    if ax is None: ax = plt.gca()
    if x: data = data.dropna(subset=[x])
    if len(data) == 0: return ax
    groups = data[hue].unique() if hue else [None]
    for i, g in enumerate(groups):
        subset = data[data[hue]==g] if hue else data
        vals = subset[x].dropna().values
        v = np.sort(vals)
        y = np.arange(1, len(v)+1) / len(v)
        ax.step(v, y, color=OKABE_ITO[i%8], lw=0.8, label=str(g))
    ax.spines[["top","right"]].set_visible(False)
    if hue: ax.legend(fontsize=6, frameon=False)
    return ax

def boxen(data, x=None, y=None, ax=None):
    if ax is None: ax = plt.gca()
    sns.boxenplot(data=data, x=x, y=y, ax=ax, palette=OKABE_ITO, linewidth=0.5, hue=x, legend=False)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def mirrored_density(data1, data2, labels=None, ax=None):
    if ax is None: ax = plt.gca()
    for i, d in enumerate([data1, data2]):
        kde = sp_stats.gaussian_kde(d)
        xg = np.linspace(d.min()-1, d.max()+1, 200)
        dens = kde(xg)
        if i == 0: ax.fill_between(xg, 0, dens, color=OKABE_ITO[0], alpha=0.4, label=labels[0] if labels else "A")
        else: ax.fill_between(xg, 0, -dens, color=OKABE_ITO[1], alpha=0.4, label=labels[1] if labels else "B")
    ax.axhline(0, color="k", lw=0.3)
    ax.legend(fontsize=6, frameon=False)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def distribution_histogram(data, x=None, bins="fd", ax=None):
    if ax is None: ax = plt.gca()
    ax.hist(data[x].dropna(), bins=bins, color=OKABE_ITO[0], alpha=0.6, edgecolor="k", lw=0.3)
    ax.spines[["top","right"]].set_visible(False)
    return ax
