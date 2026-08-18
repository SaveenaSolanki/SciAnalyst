"""Scientific illustration engine with journal-aware profiles and complete plot library."""
from .journal import get_profile, list_profiles, JOURNAL_PROFILES, JournalProfile
from .palette import (OKABE_ITO, TOL_BRIGHT, NATURE, SCIENCE, CELL,
                      PALETTES, NAMED_COLORS, register_entity, get_colour,
                      semantic_palette, export_swatches)
from .design import infer_design, DesignInference
from .statintel import recommend_test, StatRecommendation, cohens_d, format_p
from .figure import figure, multipanel, save, reset

# Import ALL plot functions
from .plots import (
    # Distribution (7)
    raincloud, half_violin, ridgeline, ecdf, boxen, distribution_histogram,
    # Comparison (6)
    box_violin_beeswarm, paired_dot, dumbbell, slopegraph, bump_chart,
    # Correlation (6)
    scatter_regression, correlation_heatmap, split_heatmap, bubble_heatmap, pair_matrix,
    # Benchmarking (4)
    critical_difference, win_tie_loss, rank_heatmap, performance_landscape,
    # Advanced (8)
    state_compass, embedding_scatter, circular_heatmap, upset_plot,
    sankey_flow, molecular_attribution, mirrored_density, evidence_network,
)

# Highcharts-style chart library (70 chart types: 49 core + 21 extended)
from .highcharts import *  # noqa: F401,F403
from .highcharts import __all__ as HC_ALL  # noqa: F401
from .highcharts_extra import *  # noqa: F401,F403
from .highcharts_extra import __all__ as HC_ALL_EXTRA  # noqa: F401
HC_ALL = HC_ALL + HC_ALL_EXTRA
