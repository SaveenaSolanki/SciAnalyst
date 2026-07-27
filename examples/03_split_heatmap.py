"""Example: Split-triangle heatmap."""
import numpy as np, pandas as pd, scianalyst as sa
rng = np.random.default_rng(42)
df = pd.DataFrame({chr(65+i): rng.normal(0,1,100) for i in range(8)})
sa.split_heatmap(df, upper="pearson", lower="spearman")
sa.save("figures/03_split_heatmap.svg")
print("Saved figures/03_split_heatmap.svg")
