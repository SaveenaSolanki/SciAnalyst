"""Benchmarking and ML model comparison plots."""

from __future__ import annotations
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from .style import OKABE_ITO

def critical_difference(ranks, labels=None, ax=None):
    """Critical difference diagram (Nemenyi post-hoc)."""
    if ax is None: ax = plt.gca()
    n = len(ranks)
    order = np.argsort(ranks)
    ax.scatter(range(n), ranks[order], s=40, color=OKABE_ITO[:n], edgecolors="k", lw=0.5)
    if labels: ax.set_xticks(range(n)); ax.set_xticklabels([labels[o] for o in order], fontsize=6)
    ax.set_ylabel("Mean rank"); ax.invert_yaxis()
    ax.spines[["top","right"]].set_visible(False)
    return ax

def win_tie_loss(matrix, row_labels=None, col_labels=None, ax=None):
    """Win–tie–loss matrix."""
    if ax is None: ax = plt.gca()
    im = ax.imshow(matrix, cmap="viridis", aspect="equal")
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            if i != j:
                ax.text(j, i, str(matrix[i,j]), ha="center", va="center", fontsize=6,
                       color="white" if matrix[i,j] > matrix.max()/2 else "black")
    if row_labels: ax.set_yticks(range(len(matrix))); ax.set_yticklabels(row_labels, fontsize=5)
    if col_labels: ax.set_xticks(range(len(matrix))); ax.set_xticklabels(col_labels, fontsize=5, rotation=90)
    return ax

def rank_heatmap(data, ax=None):
    if ax is None: ax = plt.gca()
    sns.heatmap(data.rank(axis=1).T, ax=ax, cmap="viridis_r", cbar_kws={"shrink":0.6})
    return ax

def performance_landscape(x, y, z, ax=None):
    if ax is None: ax = plt.gca()
    sc = ax.scatter(x, y, c=z, cmap="viridis", s=30, edgecolors="k", lw=0.3)
    ax.set_xlabel("Complexity"); ax.set_ylabel("Diversity")
    plt.colorbar(sc, ax=ax, shrink=0.6)
    ax.spines[["top","right"]].set_visible(False)
    return ax
