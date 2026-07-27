"""
Ridgeline / Joyplot — Many distributions stacked vertically.

Best for: Comparing 3+ distributions with minimal overlap.
"""
import scianalist as sa

df = sa.load_dataset("penguins").dropna()
sa.figure(89, 65)
sa.ridgeline(data=df, x="body_mass_g", y="species")
sa.save("figures/ridgeline.svg")
