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

# SciAnalyst chart library (70 chart types: 49 core + 21 extended)
from .charts import *  # noqa: F401,F403
from .charts import __all__ as SCALL  # noqa: F401
from .charts_extra import *  # noqa: F401,F403
from .charts_extra import __all__ as SCALL_EXTRA  # noqa: F401
SCALL = SCALL + SCALL_EXTRA

# MATLAB-class line & anchor charts (11)
from .matlab import *  # noqa: F401,F403
from .matlab import __all__ as ML_ALL  # noqa: F401

# Plotting-library signature charts (17: seaborn/matplotlib/plotly/bokeh/altair)
from .libraries import *  # noqa: F401,F403
from .libraries import __all__ as LIB_ALL  # noqa: F401
