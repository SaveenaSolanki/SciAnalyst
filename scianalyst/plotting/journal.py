"""Journal-aware figure profiles with versioned settings."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class _PanelLabel:
    style: Literal["uppercase", "lowercase"] = "uppercase"
    size_pt: int = 8
    weight: str = "bold"
    position: str = "top-left"


@dataclass
class _FontProfile:
    family: str = "Arial"
    size_pt: int = 7
    axis_size_pt: int = 8
    tick_size_pt: int = 7
    legend_size_pt: int = 7
    editable: bool = True
    embed: bool = True


@dataclass
class JournalProfile:
    """Complete figure specification for a target journal."""
    name: str
    version: str
    url: str
    accessed: str
    width_mm: int
    width_15col_mm: int = 120
    width_double_mm: int = 183
    max_height_mm: int = 247
    colour_mode: Literal["RGB", "CMYK"] = "RGB"
    dpi_min: int = 300
    dpi_preferred: int = 600
    font: _FontProfile = field(default_factory=_FontProfile)
    panel_label: _PanelLabel = field(default_factory=_PanelLabel)
    spine_visibility: str = "top_right_hidden"
    gridlines: bool = False
    background: str = "white"
    vector_format: str = "pdf"
    raster_format: str = "tiff"
    pdf_fonttype: int = 42
    ps_fonttype: int = 42
    svg_fonttype: str = "none"


# ---- Registered journal profiles ----
JOURNAL_PROFILES: dict[str, JournalProfile] = {}

def _register(p: JournalProfile):
    JOURNAL_PROFILES[p.name.lower()] = p

_register(JournalProfile(
    name="Nature", version="2025-07", url="https://www.nature.com/nature/for-authors/formatting-guide",
    accessed="2025-07-01", width_mm=89, width_double_mm=183, colour_mode="RGB",
    font=_FontProfile(family="Arial", size_pt=7, axis_size_pt=8, tick_size_pt=7),
    panel_label=_PanelLabel(style="uppercase", size_pt=8),
    vector_format="pdf", pdf_fonttype=42, ps_fonttype=42, svg_fonttype="none",
))
_register(JournalProfile(
    name="Nature Communications", version="2025-07",
    url="https://www.nature.com/ncomms/submission-guidelines/formatting-guide",
    accessed="2025-07-01", width_mm=89, width_double_mm=183, colour_mode="RGB",
    font=_FontProfile(family="Arial", size_pt=6, axis_size_pt=7, tick_size_pt=6),
    panel_label=_PanelLabel(style="uppercase", size_pt=8),
    vector_format="pdf", pdf_fonttype=42, ps_fonttype=42, svg_fonttype="none",
))
_register(JournalProfile(
    name="Cell", version="2025-07", url="https://www.cell.com/information-for-authors/figure-guidelines",
    accessed="2025-07-01", width_mm=85, width_double_mm=174, colour_mode="CMYK",
    font=_FontProfile(family="Helvetica", size_pt=6, axis_size_pt=7, tick_size_pt=6),
    panel_label=_PanelLabel(style="uppercase", size_pt=8),
    vector_format="pdf", pdf_fonttype=42, ps_fonttype=42, svg_fonttype="none",
))
_register(JournalProfile(
    name="Science", version="2025-07", url="https://www.science.org/content/page/science-information-authors",
    accessed="2025-07-01", width_mm=85, width_double_mm=178, colour_mode="RGB",
    font=_FontProfile(family="Arial", size_pt=6, axis_size_pt=7, tick_size_pt=6),
    panel_label=_PanelLabel(style="uppercase", size_pt=7),
    vector_format="pdf", pdf_fonttype=42, ps_fonttype=42, svg_fonttype="none",
))

def get_profile(journal: str = "nature") -> JournalProfile:
    """Get journal profile by name (case-insensitive)."""
    key = journal.lower()
    if key in JOURNAL_PROFILES:
        return JOURNAL_PROFILES[key]
    return JOURNAL_PROFILES.get("nature", list(JOURNAL_PROFILES.values())[0])

def list_profiles() -> list[str]:
    return [p.name for p in JOURNAL_PROFILES.values()]
