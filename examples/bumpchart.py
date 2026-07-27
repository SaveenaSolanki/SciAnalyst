"""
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
