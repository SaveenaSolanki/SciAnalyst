"""
Paired Dot Plot — Before/after with individual trajectories.

Best for: Paired/matched data (same subjects, two timepoints).
Statistical test: Wilcoxon signed-rank test.
"""
import numpy as np, pandas as pd
import scianalist as sa

rng = np.random.default_rng(42)
n = 25
df = pd.DataFrame({
    "subject": np.repeat(range(n), 2),
    "time": ["Before"] * n + ["After"] * n,
    "value": np.concatenate([rng.normal(10, 3, n), rng.normal(10, 3, n) + rng.normal(2, 0.8, n)]),
})
sa.figure(89, 65)
sa.paired_dot(data=df, x="time", y="value", subject="subject")
sa.save("figures/pairedplot.svg")
