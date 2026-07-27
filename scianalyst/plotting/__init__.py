"""Plotting module — 40+ publication-ready visualizations."""

from . import datasets, style
from .distributions import raincloud, half_violin, ridgeline, ecdf, boxen, mirrored_density, distribution_histogram
from .comparisons import box_violin_beeswarm, paired_dot, dumbbell, slopegraph, bump_chart
from .correlations import scatter_regression, correlation_heatmap, split_heatmap, bubble_heatmap, pair_matrix
from .benchmarking import critical_difference, win_tie_loss, rank_heatmap, performance_landscape
from .advanced import state_compass, embedding_scatter, circular_heatmap, upset_plot, sankey_flow, evidence_network, molecular_attribution
from .layout import multipanel, figure, save, reset
