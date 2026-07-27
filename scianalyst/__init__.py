"""SciAnalyst — Scientific Figure Intelligence System.

Publication-quality figures with journal-aware profiles, semantic colours,
experimental-design inference, and adversarial guardrails.
"""
__version__ = "0.3.0"

from .plotting import (
    # Journal profiles
    get_profile, list_profiles, JOURNAL_PROFILES, JournalProfile,
    # Colour system
    OKABE_ITO, TOL_BRIGHT, NATURE, SCIENCE, CELL, PALETTES, NAMED_COLORS,
    register_entity, get_colour, semantic_palette, export_swatches,
    # Design inference
    infer_design, DesignInference,
    # Statistical intelligence
    recommend_test, StatRecommendation, cohens_d, format_p,
    # Figure setup
    figure, multipanel, save, reset,
    # All plot types (31+)
    raincloud, half_violin, ridgeline, ecdf, boxen, distribution_histogram,
    box_violin_beeswarm, paired_dot, dumbbell, slopegraph, bump_chart,
    scatter_regression, correlation_heatmap, split_heatmap, bubble_heatmap, pair_matrix,
    critical_difference, win_tie_loss, rank_heatmap, performance_landscape,
    state_compass, embedding_scatter, circular_heatmap, upset_plot,
    sankey_flow, molecular_attribution, mirrored_density, evidence_network,
)
