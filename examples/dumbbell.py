"""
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
