"""Publication style, colour palettes and global settings."""

OKABE_ITO = ["#E69F00","#56B4E9","#009E73","#F0E442","#0072B2","#D55E00","#CC79A7","#000000"]
TOL_BRIGHT = ["#4477AA","#EE6677","#228833","#CCBB44","#66CCEE","#AA3377","#BBBBBB"]
TOL_VIBRANT = ["#EE7733","#0077BB","#33BBEE","#EE3377","#CC3311","#009988","#BBBBBB"]
NATURE = ["#7F3C8D","#11A579","#3969AC","#F2B701","#E73F74","#80BA5A","#E68310","#008695","#CF1C90","#f97b72"]
SCIENCE = ["#1F77B4","#FF7F0E","#2CA02C","#D62728","#9467BD","#8C564B","#E377C2","#BCBD22","#17BECF"]
CELL = ["#DC050C","#FB8072","#1965B0","#7BAFDE","#882E72","#B17BA6","#FF7F00","#FDB462","#33A02C","#B2DF8A"]
PALETTES = {"okabe_ito": OKABE_ITO, "tol_bright": TOL_BRIGHT, "tol_vibrant": TOL_VIBRANT,
            "nature": NATURE, "science": SCIENCE, "cell": CELL}

COLORS = {
    "RED": "#E41A1C", "BLUE": "#377EB8", "GREEN": "#4DAF4A", "PURPLE": "#984EA3",
    "ORANGE": "#FF7F00", "YELLOW": "#FFFF33", "BROWN": "#A65628", "PINK": "#F781BF",
    "GREY": "#999999", "BLACK": "#000000", "WHITE": "#FFFFFF",
}

import matplotlib as mpl

_global_palette = OKABE_ITO
_global_context = {}

def set_palette(name, cmap=None):
    """Set global colour palette."""
    global _global_palette
    if name in PALETTES:
        _global_palette = PALETTES[name]
    elif isinstance(name, list):
        _global_palette = name
    mpl.rcParams["axes.prop_cycle"] = mpl.cycler(color=_global_palette)

def apply_style(font="Arial", font_size=7, dpi=600):
    """Apply Nature/Science/Cell publication style."""
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [font],
        "font.size": font_size, "axes.titlesize": font_size + 1,
        "axes.labelsize": font_size, "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1, "legend.fontsize": font_size - 1,
        "figure.dpi": dpi, "savefig.dpi": dpi,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
        "axes.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False,
        "xtick.major.width": 0.5, "ytick.major.width": 0.5,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "lines.linewidth": 0.8, "lines.markersize": 3,
        "svg.fonttype": "none",
    })
    mpl.rcParams["axes.prop_cycle"] = mpl.cycler(color=_global_palette)

apply_style()
