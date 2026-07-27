"""SciAnalyst: Scientific visualization, statistical analysis & adversarial guardrails."""

__version__ = "0.2.0"

# Import plot functions at top level for `import scianalyst as sa; sa.raincloud(...)`
from .plotting import (
    # Distribution
    raincloud, half_violin, ridgeline, ecdf, boxen, mirrored_density,
    distribution_histogram,
    # Comparison
    box_violin_beeswarm, paired_dot, dumbbell, slopegraph, bump_chart,
    # Correlation
    scatter_regression, correlation_heatmap, split_heatmap, bubble_heatmap,
    pair_matrix,
    # Benchmarking
    critical_difference, win_tie_loss, rank_heatmap, performance_landscape,
    # Advanced
    state_compass, embedding_scatter, circular_heatmap, upset_plot,
    sankey_flow, evidence_network, molecular_attribution,
    # Layout
    multipanel, figure, save, reset,
)
from .plotting.datasets import load_dataset, list_datasets
from .plotting.style import set_palette, COLORS
# Viz Guide: chart chooser + analysis recommender
from .viz_guide import VizGuide, recommend_plot, explain_data, PlotRecommendation, diagnose, find_problem, find_data_pattern, plot_decision_tree, COMMON_ERRORS, BIO_PROBLEMS, DATA_PATTERNS

# Agent-based analysis modules - install separately or use scianalyst.orchestrator
# from .scistats import run_test, compute_effect_size, bootstrap_ci, check_assumptions, correct_pvalues
