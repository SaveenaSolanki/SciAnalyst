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

from . import scistats  # noqa: E402  (decision trees + real-statistics examples)
from . import stattest  # noqa: E402  (StatTest inference chooser: Mode A + Mode B)

from .scistats import (  # noqa: E402
    recommend_inference, walk, describe_test, tree_to_dict,
    INFERENCE_TREE, UNIVARIATE_TREE,
    summary_stats, percentile_inc, percentile_exc, percentrank_inc,
    percentrank_exc, frequency_table_stats, weighted_mean, weighted_median,
    geomean, harmean, shannon_index, brillouin_index, simpson_index,
    diversity_summary, roc_auc_from_counts, auc_hanley_mcneil_se,
    classification_accuracy, mean_sd_fences, trimmed_mean, winsorized_mean,
    huber_m_estimator, tukey_biweight, harrell_davis_quantile,
    power_t_test_n, bonferroni_alpha, sidak_alpha, benjamini_hochberg,
    benjamini_yekutieli, holm_bonferroni, hochberg, multiple_testing_summary,
    gamma_fn,
)
