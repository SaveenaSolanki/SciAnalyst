"""
Scatter + Regression — Correlation analysis with confidence band.

Best for: Two continuous variables.
Statistical test: Pearson or Spearman correlation.
"""
import numpy as np, pandas as pd
import scianalyst as sa

# Simulate correlated data
rng = np.random.default_rng(42)
df = pd.DataFrame({
    "Feature_A": rng.normal(0, 1, 200),
    "Feature_B": rng.normal(0, 1, 200) * 0.7 + rng.normal(0, 0.7, 200),
})
sa.figure(89, 65)
sa.scatter_regression(data=df, x="Feature_A", y="Feature_B")
sa.save("figures/scatterplot.svg")
