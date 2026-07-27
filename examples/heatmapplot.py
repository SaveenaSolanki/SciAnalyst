"""
Heatmap & Split-Triangle Heatmap — Correlation structure visualisation.

Best for: Many variables, correlation/complementarity analysis.
The split-triangle variant shows two metrics (upper/lower) simultaneously.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
df = pd.DataFrame({chr(65+i): rng.normal(0, 1, 100) for i in range(8)})

# Standard correlation heatmap
sa.figure(89, 80)
sa.correlation_heatmap(data=df)
sa.save("figures/heatmap.svg")

# Split-triangle (upper=Pearson, lower=Spearman)
sa.figure(89, 80)
sa.split_heatmap(data=df, upper="pearson", lower="spearman")
sa.save("figures/split_heatmap.svg")
