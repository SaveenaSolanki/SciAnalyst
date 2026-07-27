"""Figure setup, multi-panel layout and export."""

from __future__ import annotations
import os, matplotlib.pyplot as plt
from .style import apply_style

_current_figure = None

def figure(width=89, height=60, colormap=None, color_cycle=None):
    """Create a new figure with publication dimensions.

    Parameters
    ----------
    width : int
        Width in mm (89=single col, 120=1.5 col, 183=double col).
    height : int
        Height in mm.
    color_cycle : str or list, optional
        Colour palette name or list of hex colours.
    """
    global _current_figure
    if color_cycle:
        from .style import set_palette
        set_palette(color_cycle)
    fig, ax = plt.subplots(figsize=(width/25.4, height/25.4))
    _current_figure = fig
    return fig, ax

def multipanel(rows=1, cols=1, width=183, height=247, panel_labels=True):
    """Create a multi-panel figure grid.

    Parameters
    ----------
    rows, cols : int
        Grid dimensions.
    width, height : int
        Total figure width/height in mm (default: A4 double column).
    panel_labels : bool
        Whether to auto-add (A), (B), etc.

    Returns
    -------
    fig : plt.Figure
    axes : np.ndarray of plt.Axes
    """
    fig, axes = plt.subplots(rows, cols, figsize=(width/25.4, height/25.4))
    axes = axes.flatten() if rows*cols > 1 else [axes]
    if panel_labels:
        labels = [chr(65+i) for i in range(len(axes))]
        for ax, lbl in zip(axes, labels):
            ax.text(-0.05, 1.05, lbl, transform=ax.transAxes, fontsize=8,
                   fontweight="bold", va="bottom", ha="left")
    return fig, axes

def save(path, dpi=600, bbox_inches="tight"):
    """Save current or specified figure.

    Automatically detects format from extension (svg, pdf, png, tiff).
    SVG exports with editable fonts (svg.fonttype='none').

    Parameters
    ----------
    path : str
        Output path with extension (.svg, .pdf, .png, .tiff).
    dpi : int
        Resolution for raster formats.
    """
    fig = plt.gcf() if _current_figure is None else _current_figure
    fmt = Path(path).suffix[1:] if "." in path else "svg"
    kwargs = {"format": fmt}
    if fmt in ("tiff", "tif"):
        kwargs["pil_kwargs"] = {"compression": "tiff_lzw"}
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches=bbox_inches, pad_inches=0.05, **kwargs)
    return path

from pathlib import Path
