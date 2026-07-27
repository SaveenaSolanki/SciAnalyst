"""
ECDF — Empirical Cumulative Distribution Function.

Best for: Comparing distributions without KDE assumptions.
Statistical test: Kolmogorov-Smirnov test.
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 60)
sa.ecdf(data=df, x="body_mass_g", hue="species")
sa.save("figures/ecdf.svg")
