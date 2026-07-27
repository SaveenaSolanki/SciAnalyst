"""
Figure Setup — SciAnalyst publication configuration.

This example demonstrates how to configure the figure environment
for Nature/Science/Cell-style publication figures.
"""
import scianalyst as sa

# Set publication style
sa.set_palette("nature")  # or "science", "cell", "okabe_ito"

# Create figure with precise mm dimensions
fig, ax = sa.figure(width=89, height=60)  # single column

# Or use the multi-panel layout
fig, axes = sa.multipanel(rows=2, cols=3, width=183, height=247)
# Panel labels (A), (B), (C)... are added automatically

# Customize per-panel
for i, ax in enumerate(axes):
    ax.set_title(f"Panel {chr(65+i)}", fontsize=8, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)

# Save in publication formats
sa.save("figures/figure_setup.svg")   # Vector with editable fonts
sa.save("figures/figure_setup.pdf")   # Vector PDF
sa.save("figures/figure_setup.png")   # High-res PNG
