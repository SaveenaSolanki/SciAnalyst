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
    # Highcharts-style chart library (49 types)
    hc_line, hc_spline, hc_line_labels, hc_line_log, hc_time_series,
    hc_area, hc_area_stacked, hc_area_percentage, hc_area_negative,
    hc_area_range, hc_streamgraph,
    hc_column, hc_column_stacked, hc_column_grouped, hc_column_negative,
    hc_column_range, hc_waterfall, hc_pareto, hc_histogram,
    hc_bar, hc_bar_stacked,
    hc_pie, hc_donut, hc_semi_donut, hc_pie_variable,
    hc_scatter, hc_scatter_jitter, hc_bubble, hc_packed_bubble,
    hc_boxplot, hc_errorbar,
    hc_heatmap, hc_treemap, hc_sunburst,
    hc_sankey, hc_chord, hc_networkgraph, hc_arc_diagram,
    hc_funnel, hc_pyramid, hc_radar, hc_polar, hc_gauge,
    hc_solid_gauge, hc_bell_curve, hc_xrange, hc_timeline,
    hc_parallel_coordinates, hc_vector, hc_wind_rose, hc_bullet,
    # Highcharts-style extended families (21 types: combinations, dynamic,
    # 3D, dependency wheel, lollipop, venn, neural network, column pyramid,
    # org chart, annotations, tilemap, variwide, windbarb)
    hc_combo_column_line, hc_combo_multi_axes, hc_combo_column_pie, hc_combo_pareto,
    hc_dynamic_line, hc_dynamic_gauge,
    hc_3d_scatter, hc_3d_column, hc_3d_line, hc_3d_surface,
    hc_dependency_wheel, hc_lollipop, hc_venn, hc_neural_network,
    hc_column_pyramid, hc_organization, hc_annotated_chart,
    hc_tilemap, hc_variwide, hc_windbarb,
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
