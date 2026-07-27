"""
Box + Violin + Beeswarm — Publication-ready group comparison.

Best for: Comparing distributions across 2-6 groups.
Shows: Full density (violin), quartiles (box), all points (beeswarm).
"""
import numpy as np, pandas as pd
import scianalyst as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 65)
sa.box_violin_beeswarm(data=df, x="species", y="body_mass_g")
sa.save("figures/boxplot.svg")
