"""
Raincloud Plot — violin + box + individual points + optional paired lines.

Best for: Full distribution comparison across groups.
Statistical test: Mann-Whitney U (2 groups) or Kruskal-Wallis (3+).
"""
import numpy as np, pandas as pd
import scianalyst as sa

df = sa.load_dataset("penguins").dropna()

# Basic raincloud
sa.figure(89, 65)
sa.raincloud(data=df, x="species", y="body_mass_g")
sa.save("figures/raincloud.svg")
