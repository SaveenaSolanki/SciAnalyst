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
    # SciAnalyst chart chart library (49 types)
    sc_line, sc_spline, sc_line_labels, sc_line_log, sc_time_series,
    sc_area, sc_area_stacked, sc_area_percentage, sc_area_negative,
    sc_area_range, sc_streamgraph,
    sc_column, sc_column_stacked, sc_column_grouped, sc_column_negative,
    sc_column_range, sc_waterfall, sc_pareto, sc_histogram,
    sc_bar, sc_bar_stacked,
    sc_pie, sc_donut, sc_semi_donut, sc_pie_variable,
    sc_scatter, sc_scatter_jitter, sc_bubble, sc_packed_bubble,
    sc_boxplot, sc_errorbar,
    sc_heatmap, sc_treemap, sc_sunburst,
    sc_sankey, sc_chord, sc_networkgraph, sc_arc_diagram,
    sc_funnel, sc_pyramid, sc_radar, sc_polar, sc_gauge,
    sc_solid_gauge, sc_bell_curve, sc_xrange, sc_timeline,
    sc_parallel_coordinates, sc_vector, sc_wind_rose, sc_bullet,
    # SciAnalyst chart extended families (21 types: combinations, dynamic,
    # 3D, dependency wheel, lollipop, venn, neural network, column pyramid,
    # org chart, annotations, tilemap, variwide, windbarb)
    sc_combo_column_line, sc_combo_multi_axes, sc_combo_column_pie, sc_combo_pareto,
    sc_dynamic_line, sc_dynamic_gauge,
    sc_3d_scatter, sc_3d_column, sc_3d_line, sc_3d_surface,
    sc_dependency_wheel, sc_lollipop, sc_venn, sc_neural_network,
    sc_column_pyramid, sc_organization, sc_annotated_chart,
    sc_tilemap, sc_variwide, sc_windbarb,
    # MATLAB-class line & anchor charts (11)
    sc_loglog, sc_semilogx, sc_semilogy, sc_fplot, sc_fplot3,
    sc_stairs, sc_stackplot, sc_spy, sc_ribbon, sc_plotyy, sc_stem,
    # MATLAB correlation/clustering/contour/surface/directional/distribution (25)
    sc_corr_circle, sc_dendrogram,
    sc_contour, sc_contourf, sc_contour3, sc_surf, sc_surfl,
    sc_mesh, sc_meshc, sc_meshz, sc_fcontour, sc_pcolor,
    sc_quiver3, sc_compass, sc_feather, sc_polarscatter,
    sc_polarhistogram, sc_fpolarplot,
    sc_histogram2, sc_binscatter, sc_swarmchart, sc_stem3,
    sc_fill, sc_comet, sc_comet3,
    # Plotting-library signature charts (17)
    slib_relplot, slib_pairplot, slib_boxplot, slib_heatmap, slib_countplot,
    slib_kdeplot, mlib_scatter, mlib_histogram, mlib_errorbar, mlib_multiline,
    plib_scatter_trend, plib_bubble, plib_line, kblib_circle_glyph,
    kblib_overlaid_hist, alib_bar_encoding, alib_scatter_encoding,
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


def load_dataset(name: str = "penguins") -> "pd.DataFrame":
    """Load a bundled classic dataset.

    Supported: penguins, iris, tips, mpg, diamonds, planets, geyser, anscombe,
    exercise, flights, fmri. Datasets are stored as CSV in ``scianalyst/data``
    (offline-safe) and power the demo gallery and plotting-library examples.
    """
    import os
    import pandas as pd
    p = os.path.join(os.path.dirname(__file__), "data", f"{name.lower()}.csv")
    if os.path.exists(p):
        return pd.read_csv(p)
    raise ValueError(f"unknown dataset: {name!r}. Use list_datasets() to see options.")


def list_datasets() -> list[str]:
    """Return the names of all bundled datasets."""
    import os
    d = os.path.join(os.path.dirname(__file__), "data")
    return sorted(f[:-4] for f in os.listdir(d) if f.endswith(".csv"))
