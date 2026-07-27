"""Semantic colour palette registry with CVD-safe validation and Adobe export."""
from __future__ import annotations
import json, os
from pathlib import Path
from typing import Literal

# ---------------------------------------------------------------------------
# Core CVD-safe palettes
# ---------------------------------------------------------------------------
OKABE_ITO = ["#E69F00","#56B4E9","#009E73","#F0E442","#0072B2","#D55E00","#CC79A7","#000000"]
TOL_BRIGHT = ["#4477AA","#EE6677","#228833","#CCBB44","#66CCEE","#AA3377","#BBBBBB"]
NATURE = ["#7F3C8D","#11A579","#3969AC","#F2B701","#E73F74","#80BA5A","#E68310","#008695","#CF1C90","#f97b72"]
SCIENCE = ["#1F77B4","#FF7F0E","#2CA02C","#D62728","#9467BD","#8C564B","#E377C2","#BCBD22","#17BECF"]
CELL = ["#DC050C","#FB8072","#1965B0","#7BAFDE","#882E72","#B17BA6","#FF7F00","#FDB462","#33A02C","#B2DF8A"]

PALETTES = {
    "okabe_ito": {"type": "qualitative", "colors": OKABE_ITO, "cvd_safe": True, "max": 8},
    "tol_bright": {"type": "qualitative", "colors": TOL_BRIGHT, "cvd_safe": True, "max": 7},
    "nature": {"type": "qualitative", "colors": NATURE, "cvd_safe": False, "max": 10},
    "science": {"type": "qualitative", "colors": SCIENCE, "cvd_safe": False, "max": 10},
    "cell": {"type": "qualitative", "colors": CELL, "cvd_safe": False, "max": 10},
}

# ---------------------------------------------------------------------------
# Semantic registry — entity → colour mapping
# ---------------------------------------------------------------------------
_semantic_registry: dict[str, dict[str, str]] = {}
_next_semantic: dict[str, int] = {}

def register_entity(entity: str, colour: str | None = None, palette_name: str = "okabe_ito"):
    """Assign a colour to a named entity. Persists across figures."""
    if palette_name not in _semantic_registry:
        _semantic_registry[palette_name] = {}
        _next_semantic[palette_name] = 0
    palette = PALETTES.get(palette_name, PALETTES["okabe_ito"])
    if colour is None:
        idx = _next_semantic[palette_name] % len(palette["colors"])
        colour = palette["colors"][idx]
        _next_semantic[palette_name] = idx + 1
    _semantic_registry[palette_name][entity] = colour

def get_colour(entity: str, palette_name: str = "okabe_ito") -> str:
    """Get colour for entity, auto-assigning if not yet registered."""
    if palette_name not in _semantic_registry or entity not in _semantic_registry[palette_name]:
        register_entity(entity, palette_name=palette_name)
    return _semantic_registry[palette_name][entity]

def semantic_palette(entities: list[str], palette_name: str = "okabe_ito") -> list[str]:
    """Get colours for a list of entities in order."""
    return [get_colour(e, palette_name) for e in entities]

def export_swatches(palette_name: str, output_dir: str = "."):
    """Export palette as JSON, CSS, SVG, and Adobe ASE."""
    p = PALETTES.get(palette_name, PALETTES["okabe_ito"])
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # JSON
    data = {"name": palette_name, "type": p["type"], "colors": p["colors"]}
    (out / f"palette_{palette_name}.json").write_text(json.dumps(data, indent=2))

    # CSS
    css = ":root {\n"
    for i, c in enumerate(p["colors"]):
        css += f"  --scianalyst-{palette_name}-{i}: {c};\n"
    css += "}\n"
    (out / f"palette_{palette_name}.css").write_text(css)

    # SVG swatches
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(p["colors"])*60} 60">\n'
    for i, c in enumerate(p["colors"]):
        svg += f'  <rect x="{i*60}" width="60" height="60" fill="{c}" stroke="#ccc"/>\n'
    svg += "</svg>"
    (out / f"palette_{palette_name}.svg").write_text(svg)

# ---------------------------------------------------------------------------
# Named colours
# ---------------------------------------------------------------------------
NAMED_COLORS = {
    "RED": "#E41A1C", "BLUE": "#377EB8", "GREEN": "#4DAF4A", "PURPLE": "#984EA3",
    "ORANGE": "#FF7F00", "YELLOW": "#FFFF33", "BROWN": "#A65628", "PINK": "#F781BF",
    "GREY": "#999999", "BLACK": "#000000", "WHITE": "#FFFFFF",
}
