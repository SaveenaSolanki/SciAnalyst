"""Example: Raincloud + paired plot."""
import scianalyst as sa
df = sa.load_dataset("penguins")
sa.raincloud(data=df, x="species", y="body_mass_g")
sa.save("figures/01_raincloud.svg")
print("Saved figures/01_raincloud.svg")
