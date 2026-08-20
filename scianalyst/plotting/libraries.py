"""Signature chart of each major Python plotting library, rendered in
SciAnalyst's publication style on the classic seaborn/matplotlib datasets.

Each function reproduces the *chart recipe* of the named library and returns
the exact library call that generates it, so you can run it natively too:

* Seaborn  — statistical graphics, little code, Pandas-native
* Matplotlib — foundational, pixel-perfect control
* Plotly   — interactive / web-ready dashboards
* Bokeh    — large datasets, streaming, web
* Altair   — declarative grammar of graphics

Function prefixes: ``slib_`` (seaborn), ``mlib_`` (matplotlib),
``plib_`` (plotly), ``kblib_`` (bokeh), ``alib_`` (altair).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as MplRect
from matplotlib.lines import Line2D

from .palette import OKABE_ITO
from .figure import figure, save
from . import charts as C  # reuse sc_ helpers

__all__ = [
    "slib_relplot", "slib_pairplot", "slib_boxplot", "slib_heatmap", "slib_countplot", "slib_kdeplot",
    "mlib_scatter", "mlib_histogram", "mlib_errorbar", "mlib_multiline",
    "plib_scatter_trend", "plib_bubble", "plib_line",
    "kblib_circle_glyph", "kblib_overlaid_hist",
    "alib_bar_encoding", "alib_scatter_encoding",
]

LIBRARY_RECIPES = {}


def _clean(ax):
    for s in ("top", "right"):
        sp = ax.spines.get(s)
        if sp is not None:
            sp.set_visible(False)
    return ax


# ===========================================================================
# Seaborn — statistical graphics
# ===========================================================================

def slib_relplot(data, x, y, hue=None, palette=OKABE_ITO, ax=None, kind="scatter"):
    """Seaborn-style relational plot (the ``sns.relplot`` / ``sns.scatterplot``
    signature): scatter with an optional hue grouping and best-fit line."""
    ax = plt.gca() if ax is None else ax
    if hue and hue in data.columns:
        for i, g in enumerate(data[hue].dropna().unique()):
            sub = data[data[hue] == g]
            ax.scatter(sub[x], sub[y], s=16, color=palette[i % len(palette)],
                       alpha=0.8, label=g, edgecolor="white", lw=0.3)
            if kind == "lm":
                m, b = np.polyfit(sub[x], sub[y], 1)
                ax.plot(sub[x], m * sub[x] + b, color=palette[i % len(palette)], lw=1.0)
        ax.legend(fontsize=6, frameon=False)
    else:
        ax.scatter(data[x], data[y], s=16, color=palette[0], alpha=0.8,
                   edgecolor="white", lw=0.3)
    ax.set_xlabel(x, fontsize=7); ax.set_ylabel(y, fontsize=7)
    LIBRARY_RECIPES["slib_relplot"] = f"sns.relplot(data, x={x!r}, y={y!r}, hue={hue!r})"
    return _clean(ax)


def slib_pairplot(data, vars=None, hue=None, palette=OKABE_ITO, ax=None):
    """Seaborn-style pairplot — lower triangle scatter, diagonal histograms."""
    cols = vars or [c for c in data.columns if pd.api.types.is_numeric_dtype(data[c])]
    if ax is None:
        fig, ax = plt.subplots(dpi=150)
    n = len(cols)
    ax.set_xlim(-0.5, n - 0.5); ax.set_ylim(-0.5, n - 0.5); ax.set_axis_off()
    groups = data[hue].dropna().unique() if hue and hue in data.columns else [None]
    for i in range(n):
        for j in range(n):
            xx, yy = j, n - 1 - i
            if i == j:
                ax.add_patch(MplRect((xx - 0.45, yy - 0.45), 0.9, 0.9, facecolor="none",
                                     edgecolor="0.85", lw=0.4))
                vals = data[cols[i]].dropna()
                ax.hist(vals, bins=12, color=palette[0], alpha=0.4, orientation="horizontal",
                        range=(vals.min(), vals.max()), width=0.7)
            else:
                ax.add_patch(MplRect((xx - 0.45, yy - 0.45), 0.9, 0.9, facecolor="#fafafe",
                                     edgecolor="0.85", lw=0.4))
                for gi, g in enumerate(groups):
                    sub = data if g is None else data[data[hue] == g]
                    ax.scatter(sub[cols[i]], sub[cols[j]], s=3,
                               color=palette[0] if g is None else palette[gi % len(palette)],
                               alpha=0.45, linewidths=0)
        ax.text(i, n - 1 - i + 0.62, cols[i], ha="center", fontsize=5.5, color="#475569")
    if len(groups) > 1:
        handles = [Line2D([], [], color=palette[gi % len(palette)], label=str(g))
                   for gi, g in enumerate(groups)]
        ax.legend(handles=handles, fontsize=6, frameon=False, loc="upper right")
    LIBRARY_RECIPES["slib_pairplot"] = f"sns.pairplot(data, vars={vars!r}, hue={hue!r})"
    return ax


def slib_boxplot(data, x, y=None, palette=OKABE_ITO, ax=None):
    """Seaborn-style box plot grouped by a categorical column."""
    ax = plt.gca() if ax is None else ax
    groups = data[x].dropna().unique()
    ys = [data[data[x] == g][y].dropna() for g in groups]
    bp = ax.boxplot(ys, patch_artist=True, widths=0.5,
                    medianprops=dict(color="k", lw=0.8),
                    flierprops=dict(markersize=2.5, markerfacecolor="0.5"))
    for i, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(palette[i % len(palette)]); patch.set_alpha(0.7)
    ax.set_xticks(np.arange(1, len(groups) + 1))
    ax.set_xticklabels([str(g) for g in groups], fontsize=6)
    ax.set_ylabel(y, fontsize=7)
    LIBRARY_RECIPES["slib_boxplot"] = f"sns.boxplot(data, x={x!r}, y={y!r})"
    return _clean(ax)


def slib_heatmap(data, annot=True, cmap="Blues", ax=None):
    """Seaborn-style annotated heatmap of a correlation/rectangular matrix."""
    ax = plt.gca() if ax is None else ax
    m = np.asarray(data, float)
    im = ax.imshow(m, cmap=cmap, aspect="auto")
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    if annot:
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center", fontsize=5,
                        color="white" if np.abs(m[i, j]) > 0.5 * np.nanmax(np.abs(m)) else "k")
    if hasattr(data, "columns") and hasattr(data, "index"):
        ax.set_xticks(range(m.shape[1])); ax.set_xticklabels(data.columns, fontsize=5.5, rotation=30, ha="right")
        ax.set_yticks(range(m.shape[0])); ax.set_yticklabels(data.index, fontsize=5.5)
    LIBRARY_RECIPES["slib_heatmap"] = f"sns.heatmap(data, annot={annot})"
    return ax


def slib_countplot(data, x, palette=OKABE_ITO, ax=None):
    """Seaborn-style count plot — bar of category frequencies."""
    ax = plt.gca() if ax is None else ax
    counts = data[x].value_counts()
    ax.bar(range(len(counts)), counts.values, color=palette[:len(counts)],
           edgecolor="white", lw=0.3)
    ax.set_xticks(range(len(counts)))
    ax.set_xticklabels([str(c) for c in counts.index], fontsize=6, rotation=30, ha="right")
    ax.set_ylabel("count", fontsize=7)
    LIBRARY_RECIPES["slib_countplot"] = f"sns.countplot(data, x={x!r})"
    return _clean(ax)


def slib_kdeplot(data, x, hue=None, palette=OKABE_ITO, ax=None):
    """Seaborn-style KDE density plot, optionally per group."""
    from scipy import stats
    ax = plt.gca() if ax is None else ax
    groups = data[hue].dropna().unique() if hue and hue in data.columns else [None]
    for i, g in enumerate(groups):
        vals = (data if g is None else data[data[hue] == g])[x].dropna()
        if len(vals) < 3:
            continue
        kde = stats.gaussian_kde(vals)
        xs = np.linspace(vals.min() - 0.5 * vals.std(), vals.max() + 0.5 * vals.std(), 200)
        ax.fill_between(xs, kde(xs), alpha=0.3, color=palette[i % len(palette)],
                        label=str(g) if g is not None else None)
        ax.plot(xs, kde(xs), lw=1.1, color=palette[i % len(palette)])
    if len(groups) > 1:
        ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel(x, fontsize=7); ax.set_ylabel("density", fontsize=7)
    LIBRARY_RECIPES["slib_kdeplot"] = f"sns.kdeplot(data, x={x!r}, hue={hue!r})"
    return _clean(ax)


# ===========================================================================
# Matplotlib — foundational
# ===========================================================================

def mlib_scatter(x, y, color="#1f77b4", ax=None, s=20, alpha=0.7):
    """Matplotlib-style scatter — the canonical `plt.scatter`."""
    ax = plt.gca() if ax is None else ax
    ax.scatter(x, y, s=s, color=color, alpha=alpha, edgecolor="white", lw=0.4)
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("y", fontsize=8)
    LIBRARY_RECIPES["mlib_scatter"] = "plt.scatter(x, y, s=20)"
    return _clean(ax)


def mlib_histogram(x, bins=15, color="#1f77b4", ax=None, density=True):
    """Matplotlib-style histogram with normal overlay (`plt.hist`)."""
    from scipy import stats
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    ax.hist(x, bins=bins, density=density, color=color, alpha=0.6,
            edgecolor="white", lw=0.3)
    mu, sd = x.mean(), x.std(ddof=1)
    xs = np.linspace(x.min(), x.max(), 200)
    ax.plot(xs, stats.norm.pdf(xs, mu, sd), lw=1.3, color="#d62728")
    ax.set_xlabel("value", fontsize=8); ax.set_ylabel("density", fontsize=8)
    LIBRARY_RECIPES["mlib_histogram"] = "plt.hist(x, bins=15, density=True)"
    return _clean(ax)


def mlib_errorbar(x, y, yerr, ax=None, fmt="o", capsize=3, color="#2ca02c"):
    """Matplotlib-style errorbar — the canonical `plt.errorbar`."""
    ax = plt.gca() if ax is None else ax
    ax.errorbar(x, y, yerr=yerr, fmt=fmt, color=color, ecolor="0.3",
                elinewidth=0.9, capsize=capsize, markersize=4)
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("y", fontsize=8)
    LIBRARY_RECIPES["mlib_errorbar"] = "plt.errorbar(x, y, yerr, fmt='o')"
    return _clean(ax)


def mlib_multiline(x, series, ax=None, style="0123"):
    """Matplotlib-style multi-series lines with distinct styles."""
    ax = plt.gca() if ax is None else ax
    for i, (name, vals) in enumerate(series.items()):
        ax.plot(x, vals, ls=["-", "--", ":", "-."][i % 4], lw=1.2,
                color=plt.cm.viridis(i / max(len(series) - 1, 1)), label=name)
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("value", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    LIBRARY_RECIPES["mlib_multiline"] = "for s in series: plt.plot(x, s, linestyle=...)"
    return _clean(ax)


# ===========================================================================
# Plotly — interactive / web
# ===========================================================================

def plib_scatter_trend(x, y, ax=None, color="#636efa"):
    """Plotly-style interactive scatter (`px.scatter`) with a fitted trend
    (rendered statically here; native `px.scatter` adds hover/zoom/pan)."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    good = np.isfinite(x) & np.isfinite(y)
    x, y = x[good], y[good]
    ax.scatter(x, y, s=14, color=color, alpha=0.75, edgecolor="white", lw=0.3)
    m, b = np.polyfit(x, y, 1)
    xs = np.linspace(x.min(), x.max(), 100)
    ax.plot(xs, m * xs + b, lw=1.4, color="#ef553b")
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("y", fontsize=8)
    LIBRARY_RECIPES["plib_scatter_trend"] = "import plotly.express as px; px.scatter(df, x, y, trendline='ols')"
    return _clean(ax)


def plib_bubble(x, y, size, color_by=None, ax=None):
    """Plotly-style bubble chart (`px.scatter` with size + color)."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float); s = np.asarray(size, float)
    s_n = 20 + 240 * (s - s.min()) / (s.max() - s.min() + 1e-12)
    if color_by is not None:
        for i, g in enumerate(np.unique(color_by)):
            m = np.asarray(color_by) == g
            ax.scatter(x[m], y[m], s=s_n[m], alpha=0.65, label=str(g),
                       edgecolor="white", lw=0.4, color=plt.cm.Set1(i % 9))
        ax.legend(fontsize=6, frameon=False)
    else:
        ax.scatter(x, y, s=s_n, alpha=0.65, edgecolor="white", lw=0.4, color="#636efa")
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("y", fontsize=8)
    LIBRARY_RECIPES["plib_bubble"] = "px.scatter(df, x, y, size=size, color=group)"
    return _clean(ax)


def plib_line(x, series, ax=None):
    """Plotly-style line chart (`px.line`) rendered statically."""
    ax = plt.gca() if ax is None else ax
    for i, (name, vals) in enumerate(series.items()):
        ax.plot(x, vals, lw=1.4, color=plt.cm.Set2(i % 8), label=name)
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("value", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    LIBRARY_RECIPES["plib_line"] = "import plotly.express as px; px.line(df, x, y, color=group)"
    return _clean(ax)


# ===========================================================================
# Bokeh — glyphs / web / large data
# ===========================================================================

def kblib_circle_glyph(x, y, color_by=None, ax=None):
    """Bokeh-style circle glyphs (`bokeh.plotting.figure().circle()`),
    rendered with plain matplotlib circles."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    if color_by is not None:
        for i, g in enumerate(np.unique(color_by)):
            m = np.asarray(color_by) == g
            ax.scatter(x[m], y[m], s=18, marker="o", alpha=0.8, label=str(g),
                       color=["#e6194b","#3cb44b","#4363d8","#f58231","#911eb4","#46f0f0","#f032e6","#bcf60c"][i % 8], edgecolor="white", lw=0.3)
        ax.legend(fontsize=6, frameon=False)
    else:
        ax.scatter(x, y, s=18, marker="o", alpha=0.8, color="#7570b3", edgecolor="white", lw=0.3)
    ax.set_xlabel("x", fontsize=8); ax.set_ylabel("y", fontsize=8)
    LIBRARY_RECIPES["kblib_circle_glyph"] = "from bokeh.plotting import figure; p.circle(x, y)"
    return _clean(ax)


def kblib_overlaid_hist(values, color="#1f77b4", ax=None, bins=20):
    """Bokeh-style histogram glyph (rendered statically)."""
    ax = plt.gca() if ax is None else ax
    ax.hist(np.asarray(values, float), bins=bins, color=color, alpha=0.7,
            edgecolor="white", lw=0.3)
    ax.set_xlabel("value", fontsize=8); ax.set_ylabel("frequency", fontsize=8)
    LIBRARY_RECIPES["kblib_overlaid_hist"] = "from bokeh.plotting import figure; p.quad(bottom=0, top=counts, left=edges[:-1], right=edges[1:])"
    return _clean(ax)


# ===========================================================================
# Altair — declarative grammar of graphics
# ===========================================================================

def alib_bar_encoding(data, x, y, ax=None):
    """Altair-style bar chart via a grammar-of-graphics encoding
    (`alt.Chart(df).mark_bar().encode(x=..., y=...)`)."""
    ax = plt.gca() if ax is None else ax
    agg = data.groupby(x)[y].mean().reset_index() if y in data.columns else None
    if agg is None:
        agg = data[x].value_counts().rename_axis(x).reset_index(name="count")
        y = "count"
    ax.bar(range(len(agg)), agg[y], color="#4c78a8", edgecolor="white", lw=0.3)
    ax.set_xticks(range(len(agg)))
    ax.set_xticklabels([str(v) for v in agg[x]], fontsize=6, rotation=30, ha="right")
    ax.set_ylabel(y, fontsize=8)
    LIBRARY_RECIPES["alib_bar_encoding"] = f"alt.Chart(df).mark_bar().encode(x={x!r}, y='mean({y})')"
    return _clean(ax)


def alib_scatter_encoding(data, x, y, color=None, ax=None):
    """Altair-style scatter via declarative encodings with optional color."""
    ax = plt.gca() if ax is None else ax
    if color and color in data.columns:
        for i, g in enumerate(data[color].dropna().unique()):
            sub = data[data[color] == g]
            ax.scatter(sub[x], sub[y], s=16, alpha=0.8, label=str(g),
                       color=plt.cm.Dark2(i % 8), edgecolor="white", lw=0.3)
        ax.legend(fontsize=6, frameon=False)
    else:
        ax.scatter(data[x], data[y], s=16, alpha=0.8, color="#4c78a8",
                   edgecolor="white", lw=0.3)
    ax.set_xlabel(x, fontsize=8); ax.set_ylabel(y, fontsize=8)
    LIBRARY_RECIPES["alib_scatter_encoding"] = f"alt.Chart(df).mark_point().encode(x={x!r}, y={y!r}, color={color!r})"
    return _clean(ax)


def recipe(name: str) -> str:
    """Return the native-library code that produces a given library chart."""
    return LIBRARY_RECIPES.get(name, "")
