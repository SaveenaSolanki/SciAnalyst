"""Figure setup, multi-panel layout and publication-quality export.

A4-optimised dimensions:
  Single column  = 89 mm  (3.50 in)
  1.5 column     = 120 mm (4.72 in)
  Double column  = 183 mm (7.20 in)
  A4 max height  = 247 mm (9.72 in)
"""

from __future__ import annotations
import os
from pathlib import Path
import matplotlib.pyplot as plt
from .style import apply_style

_current_figure: plt.Figure | None = None
_current_axes: list[plt.Axes] = []

# ===========================================================================
# DIMENSION CONSTANTS (mm → inches)
# ===========================================================================

SC, DC, A4H = 89, 183, 247  # single col, double col, A4 height
MM = 1 / 25.4  # mm to inches conversion factor


def figure(width: int = 89, height: int = 60, color_cycle: str | list | None = None):
    """Create a single-panel figure with Nature/Science/Cell publication dimensions.
    
    Parameters
    ----------
    width : int
        Width in mm. Use 89 (single col), 120 (1.5 col), or 183 (double col).
    height : int
        Height in mm. Keep ≤247 for A4.
    color_cycle : str or list, optional
        Colour palette name (e.g., "nature", "science", "cell", "okabe_ito")
        or a list of hex colour codes.
    
    Returns
    -------
    fig : plt.Figure
    ax : plt.Axes
    
    Examples
    --------
    >>> fig, ax = sa.figure(89, 70)
    >>> ax.plot([1, 2, 3], [1, 4, 9])
    >>> sa.save("plot.svg")
    """
    global _current_figure, _current_axes
    if color_cycle:
        from .style import set_palette
        set_palette(color_cycle)
    apply_style()
    fig, ax = plt.subplots(figsize=(width * MM, height * MM))
    _current_figure = fig
    _current_axes = [ax]
    return fig, ax


def multipanel(rows: int = 1, cols: int = 1, width: int = 183, height: int = 247,
               panel_labels: bool = True, palette: str | None = None):
    """Create a multi-panel figure grid with optional auto-labelling (A, B, C...).
    
    Parameters
    ----------
    rows, cols : int
        Grid dimensions.
    width, height : int
        Total figure dimensions in mm. Default 183×247 = A4 double column.
    panel_labels : bool
        If True, adds bold (A), (B), (C)... labels to each panel.
    palette : str, optional
        Colour palette name.
    
    Returns
    -------
    fig : plt.Figure
    axes : list of plt.Axes
    
    Examples
    --------
    >>> fig, axes = sa.multipanel(2, 3, 183, 247)
    >>> sa.raincloud(data, x="species", y="value", ax=axes[0])
    >>> sa.scatter_regression(data, x="x", y="y", ax=axes[1])
    >>> sa.save("figure.svg")
    """
    global _current_figure, _current_axes
    if palette:
        from .style import set_palette
        set_palette(palette)
    apply_style()
    fig, axes = plt.subplots(rows, cols, figsize=(width * MM, height * MM))
    axes_flat = axes.flatten() if rows * cols > 1 else [axes]
    if panel_labels:
        for i, ax in enumerate(axes_flat):
            ax.text(-0.06, 1.02, chr(65 + i), transform=ax.transAxes,
                   fontsize=8, fontweight="bold", va="bottom", ha="left")
    _current_figure = fig
    _current_axes = axes_flat
    return fig, axes_flat


def save(path: str, dpi: int = 600, fig: plt.Figure | None = None):
    """Save figure at publication quality.
    
    Automatically detects format from file extension:
    - .svg → SVG with editable fonts (svg.fonttype='none')
    - .pdf → Vector PDF
    - .png → 300 DPI PNG (raster)
    - .tiff → 600 DPI TIFF with LZW compression
    
    Parameters
    ----------
    path : str
        Output path (e.g., "figure.svg", "figure.pdf", "figure.png").
    dpi : int
        Resolution for raster formats.
    fig : plt.Figure, optional
        Figure to save. Uses current figure if None.
    
    Returns
    -------
    path : str
    """
    target_fig = fig if fig is not None else _current_figure if _current_figure else plt.gcf()
    ext = Path(path).suffix[1:].lower()
    os.makedirs(Path(path).parent, exist_ok=True)
    
    kwargs = {"format": ext, "dpi": dpi if ext != "svg" else 600,
              "bbox_inches": "tight", "pad_inches": 0.05}
    
    if ext == "svg":
        import matplotlib as mpl
        kwargs["dpi"] = 600
    elif ext == "tiff" or ext == "tif":
        kwargs["pil_kwargs"] = {"compression": "tiff_lzw"}
    elif ext == "png":
        kwargs["dpi"] = min(dpi, 300)  # PNG at 300 DPI is sufficient
    
    target_fig.savefig(path, **kwargs)
    return path


def reset():
    """Reset the current figure tracker."""
    global _current_figure, _current_axes
    _current_figure = None
    _current_axes = []
