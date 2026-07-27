"""Comparison and group visualisations."""

from __future__ import annotations
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from .style import OKABE_ITO

def box_violin_beeswarm(data, x=None, y=None, hue=None, ax=None):
    if ax is None: ax = plt.gca()
    uk = data[x].nunique() if x else 1; pal = OKABE_ITO[:uk] if uk <= len(OKABE_ITO) else OKABE_ITO * (uk // len(OKABE_ITO) + 1)
    sns.violinplot(data=data, x=x, y=y, ax=ax, inner=None, palette=pal, alpha=0.3, hue=x, legend=False)
    sns.boxplot(data=data, x=x, y=y, ax=ax, width=0.2, hue=x, legend=False,
                boxprops={"facecolor":"w","edgecolor":"k","lw":0.5},
                medianprops={"color":"k","lw":0.8})
    sns.stripplot(data=data, x=x, y=y, ax=ax, size=2, palette="dark:k", alpha=0.4, jitter=0.12, hue=x, legend=False)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def paired_dot(data, x=None, y=None, subject=None, ax=None):
    if ax is None: ax = plt.gca()
    groups = data[x].unique() if x else data["group"].unique()
    if len(groups) != 2: return ax
    g0, g1 = groups[0], groups[1]
    d0 = data[data[x]==g0].set_index(subject)[y] if subject else data[data[x]==g0][y]
    d1 = data[data[x]==g1].set_index(subject)[y] if subject else data[data[x]==g1][y]
    rng = np.random.default_rng(42)
    for i in d0.index:
        if i in d1.index:
            j = rng.normal(0, 0.02)
            ax.plot([0+j, 1+j], [d0[i], d1[i]], color="grey", lw=0.4, alpha=0.4)
    ax.scatter(np.zeros(len(d0)) + rng.normal(0,0.02,len(d0)), d0.values if hasattr(d0,'values') else d0,
               s=15, color=OKABE_ITO[0], edgecolors="k", lw=0.3, zorder=5)
    ax.scatter(np.ones(len(d1)) + rng.normal(0,0.02,len(d1)), d1.values if hasattr(d1,'values') else d1,
               s=15, color=OKABE_ITO[1], edgecolors="k", lw=0.3, zorder=5)
    ax.set_xticks([0,1]); ax.set_xticklabels([str(g0), str(g1)])
    ax.spines[["top","right"]].set_visible(False)
    return ax

def dumbbell(data, pairs_col=None, value_col=None, group_col=None, ax=None):
    """Dumbbell plot for paired comparisons."""
    if ax is None: ax = plt.gca()
    items = data[pairs_col].unique() if pairs_col else data.index
    for i, item in enumerate(items):
        row = data[data[pairs_col]==item] if pairs_col else data.iloc[i]
        v1, v2 = row[value_col].iloc[0] if hasattr(row[value_col], 'iloc') else row[value_col]
        ax.plot([v1, v2], [i, i], color="grey", lw=1.5)
        ax.scatter(v1, i, s=25, color=OKABE_ITO[0], edgecolors="k", lw=0.3, zorder=3)
        ax.scatter(v2, i, s=25, color=OKABE_ITO[1], edgecolors="k", lw=0.3, zorder=3)
    ax.set_yticks(range(len(items))); ax.set_yticklabels(items, fontsize=6)
    ax.spines[["top","right"]].set_visible(False); ax.invert_yaxis()
    return ax

def slopegraph(data, x=None, y=None, subject=None, ax=None):
    if ax is None: ax = plt.gca()
    for subj in data[subject].unique():
        sd = data[data[subject]==subj].sort_values(x)
        ax.plot(range(len(sd)), sd[y].values, color="grey", lw=0.3, alpha=0.5)
        ax.scatter(range(len(sd)), sd[y].values, s=8, color=OKABE_ITO[0], alpha=0.6)
    ax.set_xticks(range(len(data[x].unique()))); ax.set_xticklabels(sorted(data[x].unique()), fontsize=6)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def bump_chart(data, time_col=None, rank_col=None, id_col=None, ax=None):
    """Bump chart showing rank evolution."""
    if ax is None: ax = plt.gca()
    for subj in data[id_col].unique():
        sd = data[data[id_col]==subj].sort_values(time_col)
        ax.plot(range(len(sd)), sd[rank_col].values, color=OKABE_ITO[hash(subj)%8], lw=0.8, marker="o", ms=3)
    ax.invert_yaxis(); ax.spines[["top","right"]].set_visible(False)
    return ax
