"""Highcharts-style chart library — matplotlib equivalents of the core
Highcharts demo families (line, area, column, bar, pie, scatter, bubble,
box/error, heatmap, tree, network, funnel, gauge, polar, statistical).

Every chart follows SciAnalyst house style: CVD-safe Okabe-Ito palette,
A4-optimized typography, hidden top/right spines, small fonts.
Each function returns the matplotlib Axes it drew on.

Tag convention: ``hc_*`` = "Highcharts-compatible" chart type.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import (Wedge, FancyBboxPatch, Polygon, Circle,
                                Rectangle, PathPatch)
from matplotlib.path import Path
from matplotlib.collections import LineCollection
from scipy import stats as sp_stats

from .palette import OKABE_ITO, get_colour
from .figure import figure, save

__all__ = [
    # line
    "hc_line", "hc_spline", "hc_line_labels", "hc_line_log", "hc_time_series",
    # area
    "hc_area", "hc_area_stacked", "hc_area_percentage", "hc_area_negative",
    "hc_area_range", "hc_streamgraph",
    # column
    "hc_column", "hc_column_stacked", "hc_column_grouped", "hc_column_negative",
    "hc_column_range", "hc_waterfall", "hc_pareto", "hc_histogram",
    # bar
    "hc_bar", "hc_bar_stacked",
    # pie
    "hc_pie", "hc_donut", "hc_semi_donut", "hc_pie_variable",
    # scatter / bubble
    "hc_scatter", "hc_scatter_jitter", "hc_bubble", "hc_packed_bubble",
    # box / error
    "hc_boxplot", "hc_errorbar",
    # heatmap / tree
    "hc_heatmap", "hc_treemap", "hc_sunburst",
    # network / flow
    "hc_sankey", "hc_chord", "hc_networkgraph", "hc_arc_diagram",
    # funnel / other
    "hc_funnel", "hc_pyramid", "hc_radar", "hc_polar", "hc_gauge",
    "hc_solid_gauge", "hc_bell_curve", "hc_xrange", "hc_timeline",
    "hc_parallel_coordinates", "hc_vector", "hc_wind_rose", "hc_bullet",
]


def _ax(ax=None):
    return ax if ax is not None else plt.gca()


def _clean_spines(ax, hide=("top", "right")):
    for s in hide:
        sp = ax.spines.get(s)
        if sp is not None:
            sp.set_visible(False)
    return ax


def _series(data, series=None, y=None):
    """Return (series_names, dict_of_arrays) for line/area families."""
    if series is not None and series in data.columns:
        names = list(data[series].dropna().unique())
        groups = {g: data[data[series] == g] for g in names}
        return names, groups
    return (["Value"] if y else ["Series"]), {"Series": data}


# ===========================================================================
# LINE
# ===========================================================================

def hc_line(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Basic line chart — one or more series over x."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(g)) if x is None else np.asarray(g[x], float)
        ax.plot(xs, ys, "-o", ms=2.5, lw=1.2, color=palette[i % len(palette)], label=name)
    ax.set_xlabel(x or "Index", fontsize=7); ax.set_ylabel(y or "Value", fontsize=7)
    if len(names) > 1 or series: ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


def hc_spline(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Spline chart — smooth curve through the points (cubic interpolation)."""
    from scipy.interpolate import CubicSpline
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(ys))
        xx = np.linspace(0, len(ys) - 1, 400)
        ax.plot(xx, CubicSpline(xs, ys)(xx), lw=1.3, color=palette[i % len(palette)], label=name)
        ax.plot(xs, ys, "o", ms=2.5, color=palette[i % len(palette)])
    ax.set_ylabel(y or "Value", fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


def hc_line_labels(data, x=None, y=None, palette=OKABE_ITO, ax=None, fmt="%.1f"):
    """Line chart with data labels above each point."""
    ax = _ax(ax)
    ys = np.asarray(data[y] if y else data.iloc[:, 0], float)
    xs = np.arange(len(ys)) if x is None else np.asarray(data[x], float)
    ax.plot(xs, ys, "-o", ms=3, lw=1.2, color=palette[0])
    for xi, yi in zip(xs, ys):
        ax.annotate(fmt % yi, (xi, yi), textcoords="offset points", xytext=(0, 5),
                    fontsize=5.5, ha="center", color=palette[0])
    ax.set_xlabel(x or "Index", fontsize=7); ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_line_log(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Line chart on a logarithmic y-axis."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        ys = np.clip(ys, 1e-6, None)
        xs = np.arange(len(ys)) if x is None else np.asarray(g[x], float)
        ax.plot(xs, ys, "-o", ms=2.5, lw=1.2, color=palette[i % len(palette)], label=name)
    ax.set_yscale("log"); ax.grid(True, which="both", lw=0.2, alpha=0.4)
    ax.set_ylabel(y or "Value (log)", fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


def hc_time_series(data, date_col, value_col, series=None, palette=OKABE_ITO, ax=None):
    """Time series line chart with formatted date axis."""
    import matplotlib.dates as mdates
    ax = _ax(ax)
    df = data.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    names, groups = _series(df, series, value_col)
    for i, (name, g) in enumerate(groups.items()):
        ax.plot(g[date_col], g[value_col], lw=1.0, color=palette[i % len(palette)], label=name)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y" if len(df) > 20 else "%Y-%m-%d"))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, fontsize=5.5)
    ax.set_ylabel(value_col, fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


# ===========================================================================
# AREA
# ===========================================================================

def hc_area(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Basic area chart — line with filled area below."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(ys)) if x is None else np.asarray(g[x], float)
        ax.fill_between(xs, ys, color=palette[i % len(palette)], alpha=0.35, lw=0)
        ax.plot(xs, ys, lw=1.0, color=palette[i % len(palette)], label=name)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_area_stacked(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Stacked area chart — cumulative series."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    ys = [np.asarray(g[y] if y else g.iloc[:, 0], float) for _, g in groups.items()]
    xs = np.arange(len(ys[0])) if x is None else np.asarray(data[x].drop_duplicates().values, float)
    base = np.zeros(len(ys[0]))
    for i, (name, vals) in enumerate(zip(names, ys)):
        ax.fill_between(xs, base, base + vals, color=palette[i % len(palette)],
                        alpha=0.75, lw=0, label=name)
        base = base + vals
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_area_percentage(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """100% stacked area chart — series as percentage of total."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    ys = [np.asarray(g[y] if y else g.iloc[:, 0], float) for _, g in groups.items()]
    xs = np.arange(len(ys[0])) if x is None else np.asarray(data[x].drop_duplicates().values, float)
    total = np.sum(ys, axis=0)
    total[total == 0] = 1
    base = np.zeros(len(ys[0]))
    for i, (name, vals) in enumerate(zip(names, ys)):
        pct = vals / total * 100
        ax.fill_between(xs, base, base + pct, color=palette[i % len(palette)],
                        alpha=0.8, lw=0, label=name)
        base = base + pct
    ax.set_ylim(0, 100); ax.set_ylabel("Percent", fontsize=7)
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    return _clean_spines(ax)


def hc_area_negative(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Area chart with positive and negative values (split fill)."""
    ax = _ax(ax)
    ys = np.asarray(data[y] if y else data.iloc[:, 0], float)
    xs = np.arange(len(ys)) if x is None else np.asarray(data[x], float)
    ax.fill_between(xs, ys, 0, where=ys >= 0, color=palette[0], alpha=0.45, lw=0)
    ax.fill_between(xs, ys, 0, where=ys < 0, color=palette[3], alpha=0.45, lw=0)
    ax.plot(xs, ys, lw=0.8, color="0.25")
    ax.axhline(0, color="k", lw=0.4)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_area_range(x, low, high, palette=OKABE_ITO, ax=None, label="Range"):
    """Area range chart — filled band between low and high (CI-style)."""
    ax = _ax(ax)
    x = np.asarray(x, float); lo = np.asarray(low, float); hi = np.asarray(high, float)
    ax.fill_between(x, lo, hi, color=palette[0], alpha=0.3, lw=0, label=label)
    ax.plot(x, lo, lw=0.6, color=palette[0]); ax.plot(x, hi, lw=0.6, color=palette[0])
    ax.fill_between(x, lo, (lo + hi) / 2, color=palette[0], alpha=0.1, lw=0)
    ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


def hc_streamgraph(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Streamgraph — centred stacked area (river theme)."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    ys = [np.asarray(g[y] if y else g.iloc[:, 0], float) for _, g in groups.items()]
    xs = np.arange(len(ys[0]))
    offsets = np.zeros(len(ys[0]))
    for vals in ys:
        offsets += vals / 2
    base = -offsets
    for i, (name, vals) in enumerate(zip(names, ys)):
        ax.fill_between(xs, base, base + vals, color=palette[i % len(palette)], alpha=0.85, lw=0)
        ax.plot(xs, base + vals / 2, lw=0.3, color="white")
        base = base + vals
    ax.set_yticks([]); ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax, hide=("top", "right", "left"))


# ===========================================================================
# COLUMN
# ===========================================================================

def hc_column(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Basic column chart (vertical bars)."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    width = 0.65 / max(1, len(groups))
    cats = data[x].drop_duplicates().tolist() if x else None
    for i, (name, g) in enumerate(groups.items()):
        vals = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(vals))
        ax.bar(xs + i * width, vals, width=width, color=palette[i % len(palette)],
               label=name, edgecolor="white", lw=0.3)
    if cats is not None:
        ax.set_xticks(np.arange(len(cats)) + width * (len(groups) - 1) / 2)
        ax.set_xticklabels(cats, fontsize=5.5, rotation=30, ha="right")
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_column_stacked(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Stacked column chart."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    cats = data[x].drop_duplicates().tolist() if x else None
    vals0 = np.asarray(list(groups.values())[0][y] if y else list(groups.values())[0].iloc[:, 0], float)
    xs = np.arange(len(vals0))
    base = np.zeros(len(vals0))
    for i, (name, g) in enumerate(groups.items()):
        vals = np.asarray(g[y] if y else g.iloc[:, 0], float)
        ax.bar(xs, vals, bottom=base, width=0.6, color=palette[i % len(palette)],
               label=name, edgecolor="white", lw=0.3)
        base = base + vals
    if cats is not None:
        ax.set_xticks(xs)
        ax.set_xticklabels(cats, fontsize=5.5, rotation=30, ha="right")
    ax.legend(fontsize=6, frameon=False)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_column_grouped(data, x=None, group=None, y=None, palette=OKABE_ITO, ax=None):
    """Grouped (paired) column chart — two series side by side per category."""
    ax = _ax(ax)
    cats = data[x].dropna().unique() if x else np.arange(len(data))
    sub = data[group].dropna().unique() if group else ["A", "B"]
    width = 0.8 / len(sub)
    for i, s in enumerate(sub):
        vals = [data[(data[x] == c) & (data[group] == s)][y].sum() if x and group
                else data[y].values for c in cats]
        vals = np.asarray([data[(data[x] == c) & (data[group] == s)][y].sum()
                           if x and group else v for c, v in zip(cats, vals)], float)
        ax.bar(np.arange(len(cats)) + i * width - 0.4 + width / 2, vals, width=width,
               color=palette[i % len(palette)], label=s, edgecolor="white", lw=0.3)
    ax.set_xticks(np.arange(len(cats)))
    ax.set_xticklabels([str(c) for c in cats], fontsize=5.5, rotation=30, ha="right")
    ax.legend(fontsize=6, frameon=False)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_column_negative(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Column chart with positive and negative values (diverging colours)."""
    ax = _ax(ax)
    ys = np.asarray(data[y] if y else data.iloc[:, 0], float)
    xs = np.arange(len(ys)) if x is None else np.asarray(data[x], float)
    colors = np.where(ys >= 0, palette[2], palette[3])
    ax.bar(xs, ys, color=colors, edgecolor="white", lw=0.3)
    ax.axhline(0, color="k", lw=0.4)
    if x: ax.set_xticks(xs); ax.set_xticklabels(data[x].astype(str), fontsize=5.5, rotation=30, ha="right")
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_column_range(low, high, labels=None, palette=OKABE_ITO, ax=None):
    """Column range chart — floating columns between low and high values."""
    ax = _ax(ax)
    lo = np.asarray(low, float); hi = np.asarray(high, float)
    xs = np.arange(len(lo))
    ax.bar(xs, hi - lo, bottom=lo, width=0.55, color=palette[1], alpha=0.8,
           edgecolor="white", lw=0.3)
    if labels is not None:
        ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=5.5, rotation=30, ha="right")
    ax.set_ylabel("Range", fontsize=7)
    return _clean_spines(ax)


def hc_waterfall(stages, values, total_label="Total", palette=OKABE_ITO, ax=None):
    """Waterfall chart — incremental contributions to a total."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    n = len(vals)
    cum = np.concatenate([[0], np.cumsum(vals[:-1])])
    colors = [palette[2] if v >= 0 else palette[3] for v in vals]
    colors[-1] = palette[6]
    ax.bar(np.arange(n), vals, bottom=cum, color=colors, edgecolor="white", lw=0.4)
    for i, v in enumerate(vals):
        ax.plot([i - 0.4, i + 0.4], [cum[i] + v] * 2, color="0.3", lw=0.4)
    ax.plot([n - 0.5, n - 0.5], [0, cum[-1] + vals[-1]], color="0.3", lw=0.5, ls="--")
    labels = list(stages)
    ax.set_xticks(np.arange(n)); ax.set_xticklabels(labels, fontsize=5.5, rotation=30, ha="right")
    ax.text(n - 0.5, cum[-1] + vals[-1], total_label, fontsize=6, fontweight="bold",
            ha="left", va="bottom", color=palette[6])
    ax.set_ylabel("Value", fontsize=7)
    return _clean_spines(ax)


def hc_pareto(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Pareto chart — descending bars + cumulative percentage line."""
    ax = _ax(ax)
    df = data.copy()
    if y is None: y = df.columns[-1]
    if x is None: x = df.columns[0]
    df = df.sort_values(y, ascending=False)
    vals = df[y].values
    ax.bar(np.arange(len(vals)), vals, color=palette[0], alpha=0.85,
           edgecolor="white", lw=0.3)
    ax2 = ax.twinx()
    cum = np.cumsum(vals) / vals.sum() * 100
    ax2.plot(np.arange(len(vals)), cum, "-o", ms=3, lw=1.2, color=palette[6])
    ax2.set_ylim(0, 105); ax2.set_ylabel("Cumulative %", fontsize=6)
    ax2.spines[["top"]].set_visible(False)
    ax.set_xticks(np.arange(len(vals)))
    ax.set_xticklabels(df[x].astype(str), fontsize=5.5, rotation=30, ha="right")
    ax.set_ylabel(y, fontsize=7)
    return _clean_spines(ax)


def hc_histogram(data, x=None, bins="fd", density=False, palette=OKABE_ITO, ax=None):
    """Histogram with optional normal density overlay."""
    ax = _ax(ax)
    vals = np.asarray(data[x] if x else data, float)
    vals = vals[np.isfinite(vals)]
    ax.hist(vals, bins=bins, color=palette[0], alpha=0.6, density=density,
            edgecolor="white", lw=0.3)
    if density:
        mu, sd = vals.mean(), vals.std(ddof=1)
        xs = np.linspace(vals.min(), vals.max(), 200)
        ax.plot(xs, sp_stats.norm.pdf(xs, mu, sd), lw=1.2, color=palette[6])
    ax.set_xlabel(x or "Value", fontsize=7); ax.set_ylabel("Frequency" if not density else "Density", fontsize=7)
    return _clean_spines(ax)


# ===========================================================================
# BAR
# ===========================================================================

def hc_bar(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Basic horizontal bar chart."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    labels = data[x].astype(str).tolist() if x else [str(i) for i in range(len(data))]
    for i, (name, g) in enumerate(groups.items()):
        vals = np.asarray(g[y] if y else g.iloc[:, 0], float)
        ax.barh(np.arange(len(vals)) + i * 0.18, vals, height=0.18 * 0.9,
                color=palette[i % len(palette)], label=name, edgecolor="white", lw=0.3)
    ax.set_yticks(np.arange(len(labels)) + 0.09 * (len(groups) - 1))
    ax.set_yticklabels(labels, fontsize=5.5)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_bar_stacked(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Stacked horizontal bar chart."""
    ax = _ax(ax)
    names, groups = _series(data, series, y)
    labels = data[x].astype(str).tolist() if x else [str(i) for i in range(len(data))]
    vals0 = np.asarray(list(groups.values())[0][y] if y else list(groups.values())[0].iloc[:, 0], float)
    base = np.zeros(len(vals0))
    for i, (name, g) in enumerate(groups.items()):
        vals = np.asarray(g[y] if y else g.iloc[:, 0], float)
        ax.barh(np.arange(len(vals)), vals, left=base, height=0.55,
                color=palette[i % len(palette)], label=name, edgecolor="white", lw=0.3)
        base = base + vals
    ax.set_yticks(np.arange(len(labels))); ax.set_yticklabels(labels, fontsize=5.5)
    ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


# ===========================================================================
# PIE
# ===========================================================================

def hc_pie(labels, values, explode=None, palette=OKABE_ITO, ax=None, pct=True):
    """Basic pie chart."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    wedges, texts, autotexts = ax.pie(
        vals, labels=labels if not pct else None, explode=explode,
        colors=palette[:len(vals)], autopct="%1.1f%%" if pct else None,
        pctdistance=0.75, startangle=90, counterclock=False,
        textprops={"fontsize": 6})
    if autotexts:
        for t in autotexts: t.set_fontsize(5.5); t.set_color("white")
    ax.set(aspect="equal")
    return ax


def hc_donut(labels, values, inner_ratio=0.62, palette=OKABE_ITO, ax=None, pct=True):
    """Donut chart — pie with a hole."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    wedges, _, autotexts = ax.pie(
        vals, labels=None, colors=palette[:len(vals)],
        autopct="%1.1f%%" if pct else None, pctdistance=0.8,
        startangle=90, counterclock=False, wedgeprops=dict(width=1 - inner_ratio),
        textprops={"fontsize": 6})
    if autotexts:
        for t in autotexts: t.set_fontsize(5.5); t.set_color("white")
    ax.legend(wedges, labels, fontsize=6, frameon=False, loc="center left", bbox_to_anchor=(1.02, 0.5))
    ax.set(aspect="equal")
    return ax


def hc_semi_donut(labels, values, palette=OKABE_ITO, ax=None):
    """Semi-circle donut — half pie (gauge-style)."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    ax.pie(vals, labels=None, colors=palette[:len(vals)], startangle=180,
           counterclock=False, wedgeprops=dict(width=0.5),
           autopct="%1.0f%%", pctdistance=0.7, textprops={"fontsize": 6})
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.1, 1.25)
    ax.set(aspect="equal")
    return ax


def hc_pie_variable(labels, values, palette=OKABE_ITO, ax=None):
    """Variable-radius pie — each wedge's radius scales with its value."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    fracs = vals / vals.sum()
    radii = 0.3 + 0.7 * (vals / vals.max())
    theta = 0.0
    for i, (f, r) in enumerate(zip(fracs, radii)):
        w = Wedge(0, r, theta, theta + f * 360, width=r * 0.9,
                  facecolor=palette[i % len(palette)], edgecolor="white", lw=0.4)
        ax.add_patch(w)
        theta += f * 360
    ax.set_xlim(-1.05, 1.05); ax.set_ylim(-1.05, 1.05); ax.set(aspect="equal")
    ax.set_axis_off()
    return ax


# ===========================================================================
# SCATTER / BUBBLE
# ===========================================================================

def hc_scatter(x, y, groups=None, labels=None, palette=OKABE_ITO, ax=None):
    """Basic scatter plot, optionally coloured by group."""
    ax = _ax(ax)
    x = np.asarray(x, float); y = np.asarray(y, float)
    if groups is None:
        ax.scatter(x, y, s=14, color=palette[0], alpha=0.8, edgecolor="white", lw=0.3)
    else:
        for i, g in enumerate(np.unique(groups)):
            m = np.asarray(groups) == g
            ax.scatter(x[m], y[m], s=14, color=palette[i % len(palette)],
                       alpha=0.8, label=g, edgecolor="white", lw=0.3)
        ax.legend(fontsize=6, frameon=False)
    if labels is not None:
        for xi, yi, li in zip(x, y, labels):
            ax.annotate(str(li), (xi, yi), fontsize=5, xytext=(2, 2), textcoords="offset points")
    ax.set_xlabel("X", fontsize=7); ax.set_ylabel("Y", fontsize=7)
    return _clean_spines(ax)


def hc_scatter_jitter(x, y, groups=None, palette=OKABE_ITO, ax=None, jitter=0.06):
    """Scatter with jittered x — categorical/ordinal x-axis."""
    ax = _ax(ax)
    y = np.asarray(y, float)
    cats = np.arange(len(np.unique(x))) if groups is None else np.unique(groups)
    if groups is None:
        for i, c in enumerate(np.unique(x)):
            m = np.asarray(x) == c
            j = np.random.default_rng(7).normal(0, jitter, m.sum())
            ax.scatter(np.full(m.sum(), i) + j, y[m], s=10, color=palette[0], alpha=0.6,
                       edgecolor="white", lw=0.2)
        ax.set_xticks(np.arange(len(np.unique(x))))
        ax.set_xticklabels([str(c) for c in np.unique(x)], fontsize=6)
    else:
        for i, g in enumerate(np.unique(groups)):
            m = np.asarray(groups) == g
            j = np.random.default_rng(7).normal(0, jitter, m.sum())
            ax.scatter(np.full(m.sum(), i) + j, y[m], s=10, color=palette[i % len(palette)],
                       alpha=0.6, label=g, edgecolor="white", lw=0.2)
        ax.set_xticks(np.arange(len(np.unique(groups))))
        ax.set_xticklabels([str(g) for g in np.unique(groups)], fontsize=6)
        ax.legend(fontsize=6, frameon=False)
    ax.set_ylabel("Value", fontsize=7)
    return _clean_spines(ax)


def hc_bubble(x, y, size, groups=None, palette=OKABE_ITO, ax=None,
              size_scale=120, colorbar_label="Size"):
    """Bubble chart — point size encodes a third variable."""
    ax = _ax(ax)
    x = np.asarray(x, float); y = np.asarray(y, float); s = np.asarray(size, float)
    s_norm = size_scale * (s - s.min()) / (s.max() - s.min() + 1e-12) + 6
    if groups is None:
        sc = ax.scatter(x, y, s=s_norm, color=palette[0], alpha=0.65, edgecolor="white", lw=0.4)
    else:
        for i, g in enumerate(np.unique(groups)):
            m = np.asarray(groups) == g
            ax.scatter(x[m], y[m], s=s_norm[m], color=palette[i % len(palette)],
                       alpha=0.65, label=g, edgecolor="white", lw=0.4)
        ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel("X", fontsize=7); ax.set_ylabel("Y", fontsize=7)
    return _clean_spines(ax)


def hc_packed_bubble(values, labels=None, palette=OKABE_ITO, ax=None):
    """Packed bubble chart — non-overlapping circles sized by value."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    r = np.sqrt(vals / vals.max()) * 0.32
    # simple row-packed layout (left-to-right rows)
    x0, y0, row_h = 0.0, 0.0, 0.0
    xs, ys = [], []
    for ri in r:
        if x0 + 2 * ri > 1.6 and x0 > 0:
            x0 = 0.0; y0 -= row_h + 2 * max(ri, 0.05); row_h = 0
        xs.append(x0 + ri); ys.append(y0 - ri); row_h = max(row_h, 2 * ri)
        x0 += 2 * ri + 0.02
    for i, (xi, yi, ri) in enumerate(zip(xs, ys, r)):
        c = Circle((xi, yi), ri, facecolor=palette[i % len(palette)], alpha=0.8,
                   edgecolor="white", lw=0.4)
        ax.add_patch(c)
        if labels is not None and ri > 0.12:
            ax.annotate(str(labels[i]), (xi, yi), ha="center", va="center",
                        fontsize=4.5, color="white", fontweight="bold")
    ax.set_xlim(-0.05, 1.65); ax.set_ylim(min(ys) - 0.35, 0.15)
    ax.set(aspect="equal"); ax.set_axis_off()
    return ax


# ===========================================================================
# BOX / ERROR
# ===========================================================================

def hc_boxplot(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Box plot — one box per group."""
    ax = _ax(ax)
    if x is None or y is None:
        groups = [np.asarray(data.iloc[:, i].dropna(), float) for i in range(data.shape[1])]
        labels = [str(c) for c in data.columns]
    else:
        labels = [str(g) for g in data[x].dropna().unique()]
        groups = [np.asarray(data[data[x] == g][y].dropna(), float) for g in data[x].dropna().unique()]
    bp = ax.boxplot(groups, patch_artist=True, widths=0.5,
                    medianprops=dict(color="k", lw=0.8),
                    flierprops=dict(markersize=2.5, markeredgecolor="0.3", markerfacecolor="0.7"))
    for j, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(palette[j % len(palette)] if len(groups) <= len(palette) else "0.8")
    ax.set_xticks(np.arange(1, len(labels) + 1))
    ax.set_xticklabels(labels, fontsize=6)
    ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_errorbar(x, mean, ci_low, ci_high, palette=OKABE_ITO, ax=None,
                labels=None, capsize=3):
    """Error-bar chart — point estimates with confidence intervals."""
    ax = _ax(ax)
    mean = np.asarray(mean, float); lo = np.asarray(ci_low, float)
    hi = np.asarray(ci_high, float)
    xs = np.arange(len(mean))
    ax.errorbar(xs, mean, yerr=[mean - lo, hi - mean], fmt="o", ms=4,
                color=palette[0], ecolor="0.35", elinewidth=0.8, capsize=capsize)
    for xi, m, l, h in zip(xs, mean, lo, hi):
        ax.plot([xi, xi], [l, h], color=palette[0], lw=0.6)
    if labels is not None:
        ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=5.5, rotation=30, ha="right")
    ax.set_ylabel("Estimate ± CI", fontsize=7)
    return _clean_spines(ax)


# ===========================================================================
# HEATMAP / TREE
# ===========================================================================

def hc_heatmap(matrix, x_labels=None, y_labels=None, palette="viridis", ax=None,
               annot=True, cmap_note=""):
    """Heatmap with colour bar and optional annotations."""
    ax = _ax(ax)
    m = np.asarray(matrix, float)
    im = ax.imshow(m, cmap=palette, aspect="auto")
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    if annot:
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                ax.text(j, i, f"{m[i, j]:.2f}", ha="center", va="center",
                        fontsize=4.5, color="white" if np.abs(m[i, j]) > 0.5 * np.nanmax(np.abs(m)) else "k")
    if x_labels: ax.set_xticks(np.arange(len(x_labels))); ax.set_xticklabels(x_labels, fontsize=5.5, rotation=30, ha="right")
    if y_labels: ax.set_yticks(np.arange(len(y_labels))); ax.set_yticklabels(y_labels, fontsize=5.5)
    return ax


def hc_treemap(labels, values, palette=OKABE_ITO, ax=None):
    """Treemap — nested rectangles sized by value (simple squarified layout)."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    total = vals.sum()
    # one-level treemap: alternate horizontal/vertical splits
    x, y, w, h = 0.0, 0.0, 1.0, 1.0
    order = np.argsort(vals)[::-1]
    for idx, i in enumerate(order):
        frac = vals[i] / total
        if w >= h:  # vertical split
            wi, hi_ = w * frac, h
        else:
            wi, hi_ = w, h * frac
        ax.add_patch(Rectangle((x, y), wi, hi_, facecolor=palette[idx % len(palette)],
                               alpha=0.85, edgecolor="white", lw=0.6))
        if wi * hi_ > 0.03:
            ax.text(x + wi / 2, y + hi_ / 2, f"{labels[i]}\n{vals[i]:.0f}",
                    ha="center", va="center", fontsize=5, color="white", fontweight="bold")
        if w >= h:
            x += wi; w -= wi
        else:
            y += hi_; h -= hi_
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_sunburst(labels, values, parents=None, palette=OKABE_ITO, ax=None):
    """Sunburst — concentric ring chart for hierarchical proportions."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    parents = [None] * len(labels) if parents is None else list(parents)
    n_levels = 1 + (max([0] + [0 if p is None else 1 for p in parents]) if any(parents) else 0)
    fracs = vals / vals.sum()
    theta = 0.0
    for i, (f, p) in enumerate(zip(fracs, parents)):
        r_in = 0.45 if p is None else 0.0
        r_out = 1.0 if p is None else 0.55
        w = Wedge(0, r_out, theta, theta + f * 360, width=r_out - r_in,
                  facecolor=palette[i % len(palette)], edgecolor="white", lw=0.4)
        ax.add_patch(w)
        mid = theta + f * 180
        if f > 0.06:
            ax.text(0.72 if p is None else 0.27, 0, f"{labels[i]}",
                    ha="center", va="center", fontsize=4.5, color="white",
                    rotation=0, transform=None)
            # annotate along the wedge mid-angle
            ang = np.deg2rad(mid)
            rr = 0.75 if p is None else 0.3
            ax.text(rr * np.cos(ang), rr * np.sin(ang), f"{labels[i]}",
                    ha="center", va="center", fontsize=4.5, color="white")
        theta += f * 360
    ax.set_xlim(-1.1, 1.1); ax.set_ylim(-1.1, 1.1); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


# ===========================================================================
# NETWORK / FLOW
# ===========================================================================

def hc_sankey(sources, targets, values, labels=None, palette=OKABE_ITO, ax=None):
    """Sankey diagram — flows between nodes via curved ribbons."""
    ax = _ax(ax)
    all_nodes = list(dict.fromkeys(list(sources) + list(targets)))
    if labels is None: labels = {n: str(n) for n in all_nodes}
    n = len(all_nodes)
    # left column: sources; right column: targets
    pos = {node: i for i, node in enumerate(all_nodes)}
    xs_src = {node: 0.0 for node in all_nodes}
    xs_tgt = {node: 1.0 for node in all_nodes}
    # vertical positions by degree of membership
    ys = {}
    for i, node in enumerate(all_nodes):
        ys[node] = 1 - (i + 0.5) / n
    total = sum(values)
    for s, t, v in zip(sources, targets, values):
        w = max(v / total * 1.4, 0.01)
        y0, y1 = ys[s], ys[t]
        verts = [(xs_src[s], y0), (xs_tgt[t], y1), (xs_tgt[t], y1 + w), (xs_src[s], y0 + w)]
        codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
        # curved ribbon
        p = PathPatch(Path([(0, y0), (0.5, y0), (0.5, y1), (1, y1),
                            (1, y1 + w), (0.5, y1 + w), (0.5, y0 + w), (0, y0 + w)],
                           [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
                            Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]),
                      facecolor=palette[all_nodes.index(s) % len(palette)],
                      alpha=0.55, edgecolor="none")
        ax.add_patch(p)
    for node in all_nodes:
        ax.add_patch(FancyBboxPatch((xs_src[node] - 0.02, ys[node] - 0.02),
                                    0.04, 0.04, boxstyle="round,pad=0.004",
                                    facecolor=palette[pos[node] % len(palette)],
                                    edgecolor="none"))
        ax.text(-0.03, ys[node], labels[node], ha="right", va="center", fontsize=5.5)
    ax.set_xlim(-0.35, 1.05); ax.set_ylim(-0.05, 1.05); ax.set(aspect="equal")
    ax.set_axis_off()
    return ax


def hc_chord(sources, targets, values, labels=None, palette=OKABE_ITO, ax=None):
    """Chord diagram — relationships between categories around a circle."""
    ax = _ax(ax)
    nodes = list(dict.fromkeys(list(sources) + list(targets)))
    if labels is None: labels = {nd: str(nd) for nd in nodes}
    n = len(nodes)
    ang = {nd: 2 * np.pi * i / n for i, nd in enumerate(nodes)}
    total = sum(values)
    # node segments
    for i, nd in enumerate(nodes):
        a0, a1 = ang[nd], ang[nd] + 2 * np.pi / n
        ax.add_patch(Wedge(0, 1.0, np.degrees(a0), np.degrees(a1),
                           width=0.12, facecolor=palette[i % len(palette)],
                           edgecolor="white", lw=0.5))
        mid = (a0 + a1) / 2
        ax.text(1.18 * np.cos(mid), 1.18 * np.sin(mid), labels[nd],
                ha="center", va="center", fontsize=5.5,
                rotation=np.degrees(mid) if -90 < np.degrees(mid) < 90 else np.degrees(mid) + 180)
    # ribbons
    for s, t, v in zip(sources, targets, values):
        a0, a1 = ang[s], ang[s] + 2 * np.pi / n
        b0, b1 = ang[t], ang[t] + 2 * np.pi / n
        w = v / total * 0.35
        # ribbon between midpoints with width w
        th = np.linspace(0, 1, 40)
        m0 = (a0 + a1) / 2; m1 = (b0 + b1) / 2
        pts = []
        for tt in th:
            angm = m0 + (m1 - m0) * tt
            pts.append((1.06 * np.cos(angm), 1.06 * np.sin(angm)))
        for tt in th:
            angm = m0 + (m1 - m0) * tt
            pts.append((1.06 * np.cos(angm + w), 1.06 * np.sin(angm + w)))
        ax.add_patch(Polygon(pts, closed=True,
                             facecolor=palette[nodes.index(s) % len(palette)],
                             alpha=0.35, edgecolor="none"))
    ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.45, 1.45); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_networkgraph(edges, node_labels=None, palette=OKABE_ITO, ax=None):
    """Network graph — nodes on a circle with straight edges."""
    ax = _ax(ax)
    nodes = list(dict.fromkeys([e[0] for e in edges] + [e[1] for e in edges]))
    if node_labels is None: node_labels = {nd: str(nd) for nd in nodes}
    n = len(nodes)
    pos = {nd: (np.cos(2 * np.pi * i / n), np.sin(2 * np.pi * i / n))
           for i, nd in enumerate(nodes)}
    for a, b in edges:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]],
                color="0.6", lw=0.5, alpha=0.7, zorder=1)
    for i, nd in enumerate(nodes):
        x, y = pos[nd]
        ax.scatter(x, y, s=120, color=palette[i % len(palette)], zorder=3,
                   edgecolor="white", lw=0.5)
        ax.annotate(node_labels[nd], (x, y), fontsize=5.5, ha="center", va="center",
                    color="white", fontweight="bold")
    ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_arc_diagram(sources, targets, values, labels=None, palette=OKABE_ITO, ax=None):
    """Arc diagram — nodes on a line, curved edges above it."""
    ax = _ax(ax)
    nodes = list(dict.fromkeys(list(sources) + list(targets)))
    if labels is None: labels = {nd: str(nd) for nd in nodes}
    n = len(nodes)
    xs = {nd: i / (n - 1) for i, nd in enumerate(nodes)}
    for s, t, v in zip(sources, targets, values):
        x0, x1 = xs[s], xs[t]
        if x0 == x1: continue
        h = abs(x1 - x0) * 0.5 * (1 + v / max(values))
        seg = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4]
        verts = [(x0, 0), ((x0 + x1) / 2, h), ((x0 + x1) / 2, h), (x1, 0)]
        ax.add_patch(PathPatch(Path(verts, seg),
                               facecolor="none",
                               edgecolor=palette[nodes.index(s) % len(palette)],
                               lw=0.8 * v / max(values) + 0.2, alpha=0.7))
    for i, nd in enumerate(nodes):
        ax.scatter(xs[nd], 0, s=160, color=palette[i % len(palette)], zorder=3,
                   edgecolor="white", lw=0.5)
        ax.annotate(labels[nd], (xs[nd], 0), fontsize=5.5, ha="center",
                    va="center", color="white", fontweight="bold")
    ax.set_xlim(-0.08, 1.08); ax.set_ylim(-0.35, 0.6); ax.set_axis_off()
    return ax


# ===========================================================================
# FUNNEL / PYRAMID
# ===========================================================================

def hc_funnel(stages, values, palette=OKABE_ITO, ax=None, pct=True):
    """Funnel chart — decreasing widths per stage."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    n = len(vals)
    width_max = 0.8
    for i, (stage, v) in enumerate(zip(stages, vals)):
        w = width_max * v / vals[0]
        y = 1 - (i + 0.5) / n
        ax.add_patch(Rectangle((0.5 - w / 2, y - 0.5 / n), w, 1 / n * 0.95,
                               facecolor=palette[i % len(palette)], alpha=0.85,
                               edgecolor="white", lw=0.4))
        ax.text(0.5, y, f"{stage}" + (f" ({v:.0f})" if pct else ""),
                ha="center", va="center", fontsize=5.5, color="white", fontweight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_pyramid(stages, values, palette=OKABE_ITO, ax=None):
    """Population-style pyramid — mirrored horizontal bars."""
    ax = _ax(ax)
    vals = np.asarray(values, float)
    n = len(vals)
    for i, (stage, v) in enumerate(zip(stages, vals)):
        ax.barh(i, v, height=0.6, color=palette[0], alpha=0.8, edgecolor="white", lw=0.3)
        ax.barh(i, -v, height=0.6, color=palette[3], alpha=0.8, edgecolor="white", lw=0.3)
        ax.text(v * 0.5, i, stage, ha="center", va="center", fontsize=5.5, color="white")
        ax.text(-v * 0.5, i, stage, ha="center", va="center", fontsize=5.5, color="white")
    ax.set_yticks([]); ax.axvline(0, color="k", lw=0.4)
    ax.set_ylabel("Category", fontsize=7)
    return _clean_spines(ax)


# ===========================================================================
# POLAR / RADAR / GAUGE
# ===========================================================================

def hc_radar(categories, series, palette=OKABE_ITO, ax=None):
    """Radar (spiderweb) chart — one polygon per series."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    else:
        fig = ax.figure
    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    angles += angles[:1]
    for i, (name, vals) in enumerate(series.items()):
        v = np.asarray(vals, float).tolist(); v += v[:1]
        ax.plot(angles, v, lw=1.1, color=palette[i % len(palette)], label=name)
        ax.fill(angles, v, color=palette[i % len(palette)], alpha=0.12)
    ax.set_xticks(angles[:-1]); ax.set_xticklabels(categories, fontsize=5.5)
    ax.set_ylim(0, max(np.max(list(series.values())) * 1.15, 1))
    ax.grid(True, lw=0.3, alpha=0.5)
    if len(series) > 1: ax.legend(fontsize=6, frameon=False, loc="upper right", bbox_to_anchor=(1.25, 1.1))
    return ax


def hc_polar(categories, values, palette=OKABE_ITO, ax=None):
    """Polar column chart (radial bar / wind-style)."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    vals = np.asarray(values, float)
    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False)
    ax.bar(angles, vals, width=2 * np.pi / len(categories) * 0.85,
           color=[palette[i % len(palette)] for i in range(len(categories))],
           alpha=0.8, edgecolor="white", lw=0.4)
    ax.set_xticks(angles); ax.set_xticklabels(categories, fontsize=5.5)
    ax.set_ylim(0, max(vals) * 1.15)
    return ax


def hc_gauge(value, min_v, max_v, thresholds=(0.5, 0.8), palette=OKABE_ITO, ax=None,
             label="Value"):
    """Gauge chart — semi-circular dial with a needle."""
    ax = _ax(ax)
    th = np.linspace(np.pi, 2 * np.pi, 100)
    r = 1.0
    ax.plot(np.cos(th), np.sin(th), lw=14, color="0.85", solid_capstyle="butt")
    # threshold arcs
    span = max_v - min_v
    t0, t1 = thresholds
    for lo, hi, col in [(0, t0, palette[2]), (t0, t1, palette[0]), (t1, 1, palette[3])]:
        a0 = np.pi + (lo) * np.pi
        a1 = np.pi + (hi) * np.pi
        ths = np.linspace(a0, a1, 60)
        ax.plot(np.cos(ths), np.sin(ths), lw=14, color=col, solid_capstyle="butt")
    frac = (value - min_v) / span
    ang = np.pi + frac * np.pi
    ax.annotate("", xy=(0.72 * np.cos(ang), 0.72 * np.sin(ang)),
                xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4))
    ax.add_patch(Circle((0, 0), 0.06, color="k", zorder=5))
    ax.text(0, -0.22, f"{value:g}", ha="center", fontsize=11, fontweight="bold")
    ax.text(0, -0.38, label, ha="center", fontsize=6, color="0.4")
    for f in (0, 0.25, 0.5, 0.75, 1):
        a = np.pi + f * np.pi
        ax.text(1.18 * np.cos(a), 1.18 * np.sin(a), f"{min_v + f * span:g}",
                ha="center", va="center", fontsize=5)
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-0.5, 1.3); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_solid_gauge(value, min_v, max_v, palette=OKABE_ITO, ax=None, label="Value"):
    """Solid gauge — semi-circle progress arc."""
    ax = _ax(ax)
    th = np.linspace(np.pi, 2 * np.pi, 100)
    ax.plot(np.cos(th), np.sin(th), lw=16, color="0.9", solid_capstyle="butt")
    frac = np.clip((value - min_v) / (max_v - min_v), 0, 1)
    ths = np.linspace(np.pi, np.pi + frac * np.pi, 80)
    ax.plot(np.cos(ths), np.sin(ths), lw=16, color=palette[0], solid_capstyle="butt")
    ax.text(0, 0.12, f"{value:g}", ha="center", fontsize=12, fontweight="bold")
    ax.text(0, -0.12, label, ha="center", fontsize=6, color="0.4")
    ax.set_xlim(-1.15, 1.15); ax.set_ylim(-0.25, 1.15); ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_bell_curve(data, x=None, bins="fd", palette=OKABE_ITO, ax=None):
    """Bell curve — histogram with fitted normal distribution."""
    ax = _ax(ax)
    vals = np.asarray(data[x] if x else data, float)
    vals = vals[np.isfinite(vals)]
    ax.hist(vals, bins=bins, density=True, color=palette[0], alpha=0.45,
            edgecolor="white", lw=0.3)
    mu, sd = vals.mean(), vals.std(ddof=1)
    xs = np.linspace(vals.min(), vals.max(), 300)
    ax.plot(xs, sp_stats.norm.pdf(xs, mu, sd), lw=1.4, color=palette[6],
            label=f"Normal(μ={mu:.2f}, σ={sd:.2f})")
    ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel(x or "Value", fontsize=7); ax.set_ylabel("Density", fontsize=7)
    return _clean_spines(ax)


# ===========================================================================
# RANGE / TIMELINE / PARALLEL / VECTOR / WIND
# ===========================================================================

def hc_xrange(start, end, labels=None, palette=OKABE_ITO, ax=None, categories=None):
    """X-range chart — horizontal floating bars (Gantt-style ranges)."""
    ax = _ax(ax)
    s = np.asarray(start, float); e = np.asarray(end, float)
    n = len(s)
    if categories is not None:
        for i, (si, ei, cat) in enumerate(zip(s, e, categories)):
            ax.barh(i, ei - si, left=si, height=0.55,
                    color=palette[int(cat) % len(palette)] if isinstance(cat, (int, np.integer)) else palette[0],
                    edgecolor="white", lw=0.3)
    else:
        ax.barh(np.arange(n), e - s, left=s, height=0.55, color=palette[0],
                edgecolor="white", lw=0.3)
    if labels is not None:
        ax.set_yticks(np.arange(n)); ax.set_yticklabels(labels, fontsize=5.5)
    ax.set_xlabel("Time", fontsize=7)
    return _clean_spines(ax)


def hc_timeline(events, dates, palette=OKABE_ITO, ax=None, direction="up"):
    """Timeline — vertical sequence of dated events."""
    ax = _ax(ax)
    import matplotlib.dates as mdates
    dates = pd.to_datetime(dates)
    xs = np.zeros(len(events))
    ax.plot([0, 0], [0, len(events) - 1], color="0.6", lw=1.2)
    for i, (ev, dt) in enumerate(zip(events, dates)):
        y = len(events) - 1 - i
        ax.scatter(0, y, s=30, color=palette[i % len(palette)], zorder=3,
                   edgecolor="white", lw=0.4)
        off = 0.12
        ax.annotate(ev, (0, y), xytext=(off, y), fontsize=6, ha="left", va="center")
        ax.annotate(dt.strftime("%Y-%m-%d"), (0, y), xytext=(-off, y), fontsize=5.5,
                    ha="right", va="center", color="0.4")
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.5, len(events)); ax.set_axis_off()
    return ax


def hc_parallel_coordinates(data, vars=None, group=None, palette=OKABE_ITO, ax=None):
    """Parallel coordinates — one line per observation across variables."""
    ax = _ax(ax)
    df = data.copy()
    if vars is None: vars = [c for c in df.columns if c != group]
    xs = np.arange(len(vars))
    normalized = {}
    for v in vars:
        col = pd.to_numeric(df[v], errors="coerce")
        lo, hi = col.min(), col.max()
        normalized[v] = (col - lo) / (hi - lo + 1e-12)
    if group and group in df.columns:
        for i, g in enumerate(df[group].dropna().unique()):
            m = df[group] == g
            for _, row in df[m].iterrows():
                ax.plot(xs, [normalized[v].loc[row.name] for v in vars],
                        color=palette[i % len(palette)], lw=0.25, alpha=0.3)
        import matplotlib.lines as mlines
        handles = [mlines.Line2D([], [], color=palette[i % len(palette)], label=g)
                   for i, g in enumerate(df[group].dropna().unique())]
        ax.legend(handles=handles, fontsize=6, frameon=False)
    else:
        for _, row in df.iterrows():
            ax.plot(xs, [normalized[v].loc[row.name] for v in vars], color=palette[0],
                    lw=0.2, alpha=0.2)
    ax.set_xticks(xs); ax.set_xticklabels(vars, fontsize=5.5, rotation=30, ha="right")
    ax.set_ylim(0, 1)
    return _clean_spines(ax)


def hc_vector(x, y, u, v, palette=OKABE_ITO, ax=None, color="slateblue"):
    """Vector field plot (arrows)."""
    ax = _ax(ax)
    ax.quiver(x, y, u, v, color=color, alpha=0.8, scale=None, width=0.004)
    ax.set_xlabel("X", fontsize=7); ax.set_ylabel("Y", fontsize=7)
    return _clean_spines(ax)


def hc_wind_rose(directions, speeds, palette=OKABE_ITO, ax=None):
    """Wind rose — polar histogram of directions weighted by speed."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    dirs = np.asarray(directions, float)
    spds = np.asarray(speeds, float)
    bins = np.linspace(0, 2 * np.pi, 13)
    counts, _ = np.histogram(np.deg2rad(dirs), bins=bins, weights=spds)
    mids = (bins[:-1] + bins[1:]) / 2
    width = 2 * np.pi / 12 * 0.9
    norm = counts / (counts.max() + 1e-12)
    for mid, c, nrm in zip(mids, counts, norm):
        ax.bar(mid, c, width=width, color=palette[0], alpha=0.5 + 0.5 * nrm,
               edgecolor="white", lw=0.3)
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    ax.set_xticklabels(["N", "NE", "E", "SE", "S", "SW", "W", "NW"] +
                       ["", "", "", ""], fontsize=5.5)
    return ax


def hc_bullet(actual, target, ranges, labels=None, palette=OKABE_ITO, ax=None):
    """Bullet chart — target vs actual with quality ranges."""
    ax = _ax(ax)
    actual = np.atleast_1d(actual); target = np.atleast_1d(target)
    n = len(actual)
    for i in range(n):
        rng_colors = ["#d9d9d9", "#bfbfbf", "#a6a6a6"]
        for j, rmax in enumerate(ranges):
            ax.barh(i, rmax, height=0.5, left=0, color=rng_colors[j % 3],
                    edgecolor="none")
        ax.barh(i, actual[i], height=0.3, left=0, color=palette[0], edgecolor="none")
        ax.plot([target[i], target[i]], [i - 0.3, i + 0.3], color="k", lw=1.4)
    if labels is not None:
        ax.set_yticks(np.arange(n)); ax.set_yticklabels(labels, fontsize=6)
    ax.set_xlabel("Value", fontsize=7)
    return _clean_spines(ax)
