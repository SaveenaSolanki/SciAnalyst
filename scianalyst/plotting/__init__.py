"""Scientific illustration engine with journal-aware profiles."""
from .journal import get_profile, list_profiles, JOURNAL_PROFILES, JournalProfile
from .palette import (OKABE_ITO, TOL_BRIGHT, NATURE, SCIENCE, CELL,
                      PALETTES, NAMED_COLORS, register_entity, get_colour,
                      semantic_palette, export_swatches)
from .design import infer_design, DesignInference
from .statintel import recommend_test, StatRecommendation, cohens_d, format_p
from .figure import figure, multipanel, save, reset
