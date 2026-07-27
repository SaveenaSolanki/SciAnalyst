"""Figure setup — journal-aware, mm-based, publication-ready."""
from __future__ import annotations
import os, matplotlib as mpl, matplotlib.pyplot as plt
from pathlib import Path
from .journal import get_profile, JournalProfile
from .palette import PALETTES, semantic_palette, OKABE_ITO

_current_figure: plt.Figure | None = None
_current_axes: list[plt.Axes] = []


def figure(
    width_mm: int | None = None,
    height_mm: int | None = None,
    journal: str = "nature",
    role: str = "main",
    colour_palette: str = "okabe_ito",
):
    """Create a publication-ready figure with journal-specific settings.

    Parameters
    ----------
    width_mm : int, optional
        Width in mm. Uses journal defaults if None (89 single, 183 double).
    height_mm : int, optional
        Height in mm. Defaults to aspect-ratio-based estimate.
    journal : str
        Target journal profile ("nature", "cell", "science", "nature_comms").
    role : str
        "main", "extended_data", "supplementary".
    colour_palette : str
        Palette name from palette registry.
    """
    global _current_figure, _current_axes
    profile = get_profile(journal)

    if width_mm is None:
        width_mm = profile.width_mm
    if height_mm is None:
        height_mm = int(width_mm * 0.75)  # default 4:3 aspect

    # Apply journal-specific matplotlib settings
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [profile.font.family],
        "font.size": profile.font.size_pt,
        "axes.titlesize": profile.font.axis_size_pt,
        "axes.labelsize": profile.font.axis_size_pt,
        "xtick.labelsize": profile.font.tick_size_pt,
        "ytick.labelsize": profile.font.tick_size_pt,
        "legend.fontsize": profile.font.legend_size_pt,
        "figure.dpi": profile.dpi_preferred,
        "savefig.dpi": profile.dpi_preferred,
        "pdf.fonttype": profile.pdf_fonttype,
        "ps.fonttype": profile.ps_fonttype,
        "svg.fonttype": profile.svg_fonttype,
        "axes.linewidth": 0.5,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "lines.linewidth": 0.8,
        "lines.markersize": 3,
    })

    # Set colour palette
    pal = PALETTES.get(colour_palette, PALETTES["okabe_ito"])["colors"]
    mpl.rcParams["axes.prop_cycle"] = mpl.cycler(color=pal)

    fig, ax = plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Remove top/right spines per Nature style
    ax.spines[["top", "right"]].set_visible(False)

    _current_figure = fig
    _current_axes = [ax]
    return fig, ax


def multipanel(
    rows: int = 1,
    cols: int = 1,
    width_mm: int = 183,
    height_mm: int = 247,
    journal: str = "nature",
    panel_labels: bool = True,
    label_style: str = "uppercase",
):
    """Create a multi-panel figure grid with journal-aware settings.

    Parameters
    ----------
    rows, cols : int
        Grid dimensions.
    width_mm, height_mm : int
        Total figure dimensions in mm (default A4 double column).
    journal : str
        Target journal profile.
    panel_labels : bool
        Add (A), (B), (C)... labels.
    label_style : str
        "uppercase" or "lowercase".
    """
    global _current_figure, _current_axes
    profile = get_profile(journal)

    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [profile.font.family],
        "font.size": profile.font.size_pt,
        "pdf.fonttype": profile.pdf_fonttype,
        "ps.fonttype": profile.ps_fonttype,
        "svg.fonttype": profile.svg_fonttype,
    })

    fig, axes = plt.subplots(rows, cols, figsize=(width_mm / 25.4, height_mm / 25.4))
    axes_flat = [axes] if rows * cols == 1 else axes.flatten()

    if panel_labels:
        for i, ax in enumerate(axes_flat):
            label = chr(65 + i) if label_style == "uppercase" else chr(97 + i)
            ax.text(
                -0.06, 1.02, label,
                transform=ax.transAxes,
                fontsize=profile.panel_label.size_pt,
                fontweight=profile.panel_label.weight,
                va="bottom", ha="left",
            )
            ax.spines[["top", "right"]].set_visible(False)

    _current_figure = fig
    _current_axes = axes_flat
    return fig, axes_flat


def save(
    path: str,
    dpi: int = 600,
    journal: str | None = None,
    fig: plt.Figure | None = None,
):
    """Save figure at publication quality.

    Parameters
    ----------
    path : str
        Output path (.svg, .pdf, .png, .tiff).
    dpi : int
        Resolution for raster formats.
    journal : str, optional
        Journal profile for format-specific settings.
    fig : plt.Figure, optional
    """
    target = fig or (_current_figure if _current_figure else plt.gcf())
    ext = Path(path).suffix[1:].lower()
    os.makedirs(Path(path).parent, exist_ok=True)

    kwargs = {
        "format": ext,
        "dpi": dpi if ext != "svg" else 600,
        "bbox_inches": "tight",
        "pad_inches": 0.05,
    }

    if journal:
        profile = get_profile(journal)
        if profile.colour_mode == "CMYK":
            target.set_canvas(plt.gcf().canvas)
            import io
            buf = io.BytesIO()
            target.savefig(buf, format="pdf", dpi=dpi, bbox_inches="tight")
            buf.seek(0)

    if ext in ("tiff", "tif"):
        kwargs["pil_kwargs"] = {"compression": "tiff_lzw"}
    elif ext == "png":
        kwargs["dpi"] = min(dpi, 300)

    target.savefig(path, **kwargs)
    return path


def reset():
    """Clear current figure tracker."""
    global _current_figure, _current_axes
    _current_figure = None
    _current_axes = []
