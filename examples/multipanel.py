"""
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
