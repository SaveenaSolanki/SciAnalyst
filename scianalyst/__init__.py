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
)

# Legacy API aliases
figure_setup = figure
set_palette = lambda name: None  # will be reconnected
