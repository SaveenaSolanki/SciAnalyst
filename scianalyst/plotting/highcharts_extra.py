"""Highcharts-style chart library — extended families.

Adds the remaining Highcharts core demo families:
combinations, dynamic (animated), 3D, dependency wheel, lollipop,
Venn diagram, neural network, column pyramid, org chart, drawing
(annotations), tilemap, variwide, windbarb.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import (Wedge, Circle, Polygon, Rectangle, FancyBboxPatch,
                                PathPatch, Ellipse)
from matplotlib.path import Path
from matplotlib.animation import FuncAnimation

from .palette import OKABE_ITO
from .figure import figure, save

__all__ = [
    # combinations
    "hc_combo_column_line", "hc_combo_multi_axes", "hc_combo_column_pie",
    "hc_combo_pareto",
    # dynamic
    "hc_dynamic_line", "hc_dynamic_gauge",
    # 3D
    "hc_3d_scatter", "hc_3d_column", "hc_3d_line", "hc_3d_surface",
    # more chart types
    "hc_dependency_wheel", "hc_lollipop", "hc_venn", "hc_neural_network",
    "hc_column_pyramid", "hc_organization", "hc_annotated_chart",
    "hc_tilemap", "hc_variwide", "hc_windbarb",
]


def _clean_spines(ax, hide=("top", "right")):
    for s in hide:
        sp = ax.spines.get(s)
        if sp is not None:
            sp.set_visible(False)
    return ax


# ===========================================================================
# COMBINATIONS
# ===========================================================================

def hc_combo_column_line(categories, column_values, line_values, palette=OKABE_ITO,
                         ax=None, line_label="Trend"):
    """Combination: columns + overlaid line on a shared axis."""
    ax = _ax = plt.gca() if ax is None else ax
    xs = np.arange(len(categories))
    ax.bar(xs, column_values, width=0.55, color=palette[0], alpha=0.85,
           edgecolor="white", lw=0.3, label="Bars")
    ax.plot(xs, line_values, "-o", ms=3.5, lw=1.4, color=palette[6], label=line_label)
    ax.set_xticks(xs); ax.set_xticklabels(categories, fontsize=5.5, rotation=30, ha="right")
    ax.legend(fontsize=6, frameon=False)
    return _clean_spines(ax)


def hc_combo_multi_axes(x, series_dict, palette=OKABE_ITO, ax=None):
    """Combination: multiple series on independent y-axes (left/right)."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float)
    ax2 = ax.twinx()
    sides = [ax, ax2]
    for i, (name, vals) in enumerate(series_dict.items()):
        a = sides[i % 2]
        if i % 2 == 0:
            a.plot(x, vals, "-o", ms=2.5, lw=1.2, color=palette[i % len(palette)], label=name)
        else:
            a.plot(x, vals, "-s", ms=2.5, lw=1.2, color=palette[i % len(palette)], label=name)
    for a in sides:
        a.spines.get("top").set_visible(False)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=6, frameon=False, loc="upper left")
    return ax


def hc_combo_column_pie(categories, column_values, pie_labels, pie_values,
                        palette=OKABE_ITO, ax=None, pie_loc=(0.78, 0.78), pie_size=0.32):
    """Combination: column chart with an embedded donut/pie inset."""
    ax = plt.gca() if ax is None else ax
    xs = np.arange(len(categories))
    ax.bar(xs, column_values, width=0.6, color=palette[0], alpha=0.85,
           edgecolor="white", lw=0.3)
    ax.set_xticks(xs); ax.set_xticklabels(categories, fontsize=5.5, rotation=30, ha="right")
    inset = ax.inset_axes([pie_loc[0] - pie_size / 2, pie_loc[1] - pie_size / 2,
                           pie_size, pie_size])
    inset.pie(pie_values, labels=pie_labels, colors=palette[1:1 + len(pie_values)],
              autopct="%1.0f%%", textprops={"fontsize": 5.5},
              wedgeprops=dict(width=0.45), startangle=90)
    return _clean_spines(ax)


def hc_combo_pareto(categories, values, palette=OKABE_ITO, ax=None):
    """Combination: Pareto — bars (left axis) + cumulative % (right axis)."""
    ax = plt.gca() if ax is None else ax
    vals = np.asarray(values, float)
    order = np.argsort(vals)[::-1]
    vals = vals[order]
    cats = [categories[i] for i in order]
    xs = np.arange(len(vals))
    ax.bar(xs, vals, color=palette[0], alpha=0.85, edgecolor="white", lw=0.3)
    ax2 = ax.twinx()
    cum = np.cumsum(vals) / vals.sum() * 100
    ax2.plot(xs, cum, "-o", ms=3, lw=1.2, color=palette[6])
    ax2.set_ylim(0, 105); ax2.set_ylabel("Cumulative %", fontsize=6)
    ax2.spines.get("top").set_visible(False)
    ax.set_xticks(xs); ax.set_xticklabels(cats, fontsize=5.5, rotation=30, ha="right")
    return _clean_spines(ax)


# ===========================================================================
# DYNAMIC (animated)
# ===========================================================================

def hc_dynamic_line(frames, interval_ms=300, palette=OKABE_ITO, ax=None,
                    xlabel="Time", ylabel="Value"):
    """Dynamic (live-updating) line chart — returns a FuncAnimation.

    ``frames``: iterable of y-arrays (each a new frame). Animate with
    ``plt.show()`` or save with ``anim.save('live.gif', writer='pillow')``.
    """
    if ax is None:
        fig, ax = plt.subplots()
    else:
        fig = ax.figure
    first = np.asarray(next(iter(frames)), float)
    xs = np.arange(len(first))
    (line,) = ax.plot(xs, first, lw=1.4, color=palette[0])
    ymax = max(np.nanmax(np.asarray(f, float)) for f in frames)
    ymin = min(np.nanmin(np.asarray(f, float)) for f in frames)
    ax.set_ylim(ymin - 0.1 * (ymax - ymin), ymax + 0.1 * (ymax - ymin))
    ax.set_xlabel(xlabel, fontsize=7); ax.set_ylabel(ylabel, fontsize=7)
    _clean_spines(ax)

    def _update(frame):
        line.set_ydata(np.asarray(frame, float))
        return (line,)

    anim = FuncAnimation(fig, _update, frames=list(frames), interval=interval_ms,
                         blit=True)
    return anim


def hc_dynamic_gauge(frames, min_v=0, max_v=100, interval_ms=300, palette=OKABE_ITO,
                     ax=None, label="Live value"):
    """Dynamic gauge — animated needle across frames. Returns FuncAnimation."""
    if ax is None:
        fig, ax = plt.subplots()
    else:
        fig = ax.figure
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-0.5, 1.3); ax.set_aspect("equal")
    ax.set_axis_off()
    th = np.linspace(np.pi, 2 * np.pi, 100)
    ax.plot(np.cos(th), np.sin(th), lw=14, color="0.85", solid_capstyle="butt")
    needle = ax.annotate("", xy=(1, 0), xytext=(0, 0),
                         arrowprops=dict(arrowstyle="-|>", color="k", lw=1.4))
    txt = ax.text(0, -0.22, "", ha="center", fontsize=11, fontweight="bold")
    ax.text(0, -0.38, label, ha="center", fontsize=6, color="0.4")

    def _update(v):
        frac = (v - min_v) / (max_v - min_v)
        ang = np.pi + frac * np.pi
        needle.xy = (0.72 * np.cos(ang), 0.72 * np.sin(ang))
        txt.set_text(f"{v:g}")
        return needle, txt

    anim = FuncAnimation(fig, _update, frames=list(frames), interval=interval_ms,
                         blit=False)
    return anim


# ===========================================================================
# 3D
# ===========================================================================

def hc_3d_scatter(x, y, z, groups=None, palette=OKABE_ITO, ax=None):
    """3D scatter plot."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf()
        ax = fig.add_subplot(111, projection="3d")
    x, y, z = map(lambda a: np.asarray(a, float), (x, y, z))
    if groups is None:
        ax.scatter(x, y, z, s=12, color=palette[0], alpha=0.8, depthshade=True)
    else:
        for i, g in enumerate(np.unique(groups)):
            m = np.asarray(groups) == g
            ax.scatter(x[m], y[m], z[m], s=12, color=palette[i % len(palette)],
                       alpha=0.8, label=g, depthshade=True)
        ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel("X", fontsize=6); ax.set_ylabel("Y", fontsize=6); ax.set_zlabel("Z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def hc_3d_column(categories, values, palette=OKABE_ITO, ax=None):
    """3D column chart."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    if ax is None:
        fig = plt.gcf()
        ax = fig.add_subplot(111, projection="3d")
    vals = np.asarray(values, float)
    cats = [str(c) for c in categories]
    n = len(vals)
    w = 0.5
    for i, (c, v) in enumerate(zip(cats, vals)):
        x0, y0 = i - w / 2, -w / 2
        verts = [
            [(x0, y0, 0), (x0 + w, y0, 0), (x0 + w, y0 + w, 0), (x0, y0 + w, 0)],  # base
            [(x0, y0, v), (x0 + w, y0, v), (x0 + w, y0 + w, v), (x0, y0 + w, v)],  # top
            [(x0, y0, 0), (x0 + w, y0, 0), (x0 + w, y0, v), (x0, y0, v)],          # side
            [(x0, y0 + w, 0), (x0 + w, y0 + w, 0), (x0 + w, y0 + w, v), (x0, y0 + w, v)],
            [(x0, y0, 0), (x0, y0 + w, 0), (x0, y0 + w, v), (x0, y0, v)],
            [(x0 + w, y0, 0), (x0 + w, y0 + w, 0), (x0 + w, y0 + w, v), (x0 + w, y0, v)],
        ]
        col = palette[i % len(palette)]
        ax.add_collection3d(Poly3DCollection(verts, facecolors=col, alpha=0.9,
                                             edgecolor="white", linewidths=0.3))
    ax.set_xticks(range(n)); ax.set_xticklabels(cats, fontsize=5.5, rotation=30)
    ax.set_zlabel("Value", fontsize=6)
    ax.tick_params(labelsize=5)
    ax.set_xlim(-0.6, n - 0.4); ax.set_ylim(-0.6, 0.6)
    return ax


def hc_3d_line(x, y, z, palette=OKABE_ITO, ax=None):
    """3D line chart."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf()
        ax = fig.add_subplot(111, projection="3d")
    ax.plot(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float),
            lw=1.2, color=palette[0])
    ax.set_xlabel("X", fontsize=6); ax.set_ylabel("Y", fontsize=6); ax.set_zlabel("Z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def hc_3d_surface(X, Y, Z, palette="viridis", ax=None):
    """3D surface plot."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf()
        ax = fig.add_subplot(111, projection="3d")
    X = np.asarray(X, float); Y = np.asarray(Y, float); Z = np.asarray(Z, float)
    ax.plot_surface(X, Y, Z, cmap=palette, edgecolor="none", alpha=0.95,
                    antialiased=True, rstride=1, cstride=1)
    ax.set_xlabel("X", fontsize=6); ax.set_ylabel("Y", fontsize=6); ax.set_zlabel("Z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


# ===========================================================================
# MORE CHART TYPES
# ===========================================================================

def hc_dependency_wheel(sources, targets, values, labels=None, palette=OKABE_ITO,
                        ax=None):
    """Dependency wheel — directed circular flow between nodes.

    Like a chord diagram, but ribbons are directional (arrowed ends)
    and nodes carry incoming/outgoing flows around a wheel.
    """
    ax = plt.gca() if ax is None else ax
    nodes = list(dict.fromkeys(list(sources) + list(targets)))
    if labels is None:
        labels = {nd: str(nd) for nd in nodes}
    n = len(nodes)
    total = sum(values)
    ang = {nd: 2 * np.pi * i / n for i, nd in enumerate(nodes)}
    seg = 2 * np.pi / n
    # node segments
    for i, nd in enumerate(nodes):
        a0 = ang[nd]
        ax.add_patch(Wedge(0, 1.0, np.degrees(a0), np.degrees(a0 + seg),
                           width=0.14, facecolor=palette[i % len(palette)],
                           edgecolor="white", lw=0.5))
        mid = a0 + seg / 2
        ax.text(1.2 * np.cos(mid), 1.2 * np.sin(mid), labels[nd],
                ha="center", va="center", fontsize=5.5)
    # directed ribbons (source → target)
    for s, t, v in zip(sources, targets, values):
        a0 = ang[s] + seg / 2; b0 = ang[t] + seg / 2
        w = max(v / total * 0.4, 0.02)
        if s == t:
            continue
        ccw = (b0 - a0) % (2 * np.pi) < np.pi
        th = np.linspace(0, 1, 40)
        def arc(t0, t1):
            angs = t0 + (t1 - t0) * th
            return [(1.0 * np.cos(a_), 1.0 * np.sin(a_)) for a_ in angs]
        outer = arc(a0, b0) if ccw else arc(a0, b0 - 2 * np.pi if b0 > a0 else b0)
        # build band with a constant radial width w
        band = []
        for a_ in np.linspace(a0, a0 + (b0 - a0) % (2 * np.pi) if ccw else a0 - ((a0 - b0) % (2 * np.pi)), 40):
            band.append((1.0 * np.cos(a_), 1.0 * np.sin(a_)))
        # simpler: draw an annular sector band along the wheel
        if ccw:
            th_band = np.linspace(a0, b0, 40)
        else:
            th_band = np.linspace(b0, a0, 40)
        pts = ([(1.0 * np.cos(a_), 1.0 * np.sin(a_)) for a_ in th_band] +
               [(1.07 * np.cos(a_), 1.07 * np.sin(a_)) for a_ in th_band[::-1]])
        ax.add_patch(Polygon(pts, closed=True,
                             facecolor=palette[nodes.index(s) % len(palette)],
                             alpha=0.4, edgecolor="none"))
        # arrowhead at target
        tip_a = b0
        tip = (1.03 * np.cos(tip_a), 1.03 * np.sin(tip_a))
        ax.add_patch(Circle(tip, 0.035, color=palette[nodes.index(s) % len(palette)],
                            zorder=4))
    ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
    ax.set(aspect="equal"); ax.set_axis_off()
    return ax


def hc_lollipop(x, y, palette=OKABE_ITO, ax=None):
    """Lollipop chart — stems with circles at the values."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    ax.hlines(0, x.min(), x.max(), color="0.85", lw=0.6)
    ax.vlines(x, 0, y, color=palette[0], lw=0.8, alpha=0.8)
    ax.scatter(x, y, s=26, color=palette[0], zorder=3, edgecolor="white", lw=0.4)
    ax.set_xlabel("X", fontsize=7); ax.set_ylabel("Value", fontsize=7)
    return _clean_spines(ax)


def hc_venn(sets, labels=None, palette=OKABE_ITO, ax=None):
    """Venn diagram from set sizes.

    ``sets``: dict of region → count, e.g. 2-way:
        {"A": 10, "B": 12, "AB": 3}
    or 3-way:
        {"A": 8, "B": 6, "C": 7, "AB": 2, "AC": 1, "BC": 2, "ABC": 1}
    Region areas are illustrative (symmetric layout), counts are exact labels.
    """
    ax = plt.gca() if ax is None else ax
    two = {"A", "B", "AB"} <= set(sets)
    three = {"A", "B", "C", "AB", "AC", "BC", "ABC"} <= set(sets)
    ax.set(aspect="equal"); ax.set_axis_off()
    if two:
        c1 = Circle((-0.32, 0), 0.55, facecolor=palette[0], alpha=0.35,
                    edgecolor=palette[0], lw=0.6)
        c2 = Circle((0.32, 0), 0.55, facecolor=palette[1], alpha=0.35,
                    edgecolor=palette[1], lw=0.6)
        ax.add_patch(c1); ax.add_patch(c2)
        ax.text(-0.65, 0, str(sets.get("A", 0)), fontsize=9, fontweight="bold",
                ha="center", va="center")
        ax.text(0.65, 0, str(sets.get("B", 0)), fontsize=9, fontweight="bold",
                ha="center", va="center")
        ax.text(0, 0, str(sets.get("AB", 0)), fontsize=9, fontweight="bold",
                ha="center", va="center")
        if labels:
            ax.text(-0.32, 0.78, labels[0], fontsize=7, ha="center", color="0.35")
            ax.text(0.32, 0.78, labels[1], fontsize=7, ha="center", color="0.35")
        ax.set_xlim(-1.25, 1.25); ax.set_ylim(-0.75, 1.0)
    elif three:
        centers = [(-0.42, 0.2), (0.42, 0.2), (0.0, -0.34)]
        for i, (cx, cy) in enumerate(centers):
            ax.add_patch(Circle((cx, cy), 0.52, facecolor=palette[i],
                                alpha=0.3, edgecolor=palette[i], lw=0.5))
        # region label positions (approximate)
        pos = {"A": (-0.85, 0.35), "B": (0.85, 0.35), "C": (0.0, -0.72),
               "AB": (0.0, 0.28), "AC": (-0.28, -0.12), "BC": (0.28, -0.12),
               "ABC": (0.0, -0.05)}
        for region, (px, py) in pos.items():
            if region in sets:
                ax.text(px, py, str(sets[region]), fontsize=7, fontweight="bold",
                        ha="center", va="center")
        if labels:
            for i, (cx, cy) in enumerate(centers):
                ax.text(cx * 1.0, cy + 0.85 if i < 2 else cy - 0.62, labels[i],
                        fontsize=7, ha="center", color="0.35")
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.25, 1.35)
    else:
        raise ValueError("hc_venn needs 2-way keys {A,B,AB} or 3-way keys {A,B,C,AB,AC,BC,ABC}")
    return ax


def hc_neural_network(layers, connections=None, palette=OKABE_ITO, ax=None,
                      node_labels=None):
    """Neural network drawing — layered nodes with connections.

    ``layers``: list of node counts per layer, e.g. [3, 4, 2].
    ``connections``: optional dict {(from_layer, from_idx): [(to_layer, to_idx), ...]};
    default = full feed-forward connections between consecutive layers.
    """
    ax = plt.gca() if ax is None else ax
    n_layers = len(layers)
    xs = np.arange(n_layers)
    max_nodes = max(layers)
    pos = {}
    for l, cnt in enumerate(layers):
        ys = np.linspace(-1, 1, cnt)
        for i, y in enumerate(ys):
            pos[(l, i)] = (l / max(n_layers - 1, 1), y)
    # connections (default feed-forward)
    if connections is None:
        conns = []
        for l in range(n_layers - 1):
            for i in range(layers[l]):
                for j in range(layers[l + 1]):
                    conns.append(((l, i), (l + 1, j)))
    else:
        conns = [(k, v) for k, vs in connections.items() for v in vs]
    for (a, b) in conns:
        x0, y0 = pos[a]; x1, y1 = pos[b]
        ax.plot([x0, x1], [y0, y1], color="0.7", lw=0.35, alpha=0.6, zorder=1)
    for l in range(n_layers):
        for i in range(layers[l]):
            x, y = pos[(l, i)]
            ax.scatter(x, y, s=90, color=palette[l % len(palette)], zorder=3,
                       edgecolor="white", lw=0.6)
            if node_labels and (l, i) in node_labels:
                ax.annotate(str(node_labels[(l, i)]), (x, y + 0.14), fontsize=5,
                            ha="center", color="0.35")
    ax.set_xticks(xs / max(n_layers - 1, 1))
    ax.set_xticklabels([f"Layer {l + 1}" for l in range(n_layers)], fontsize=6)
    ax.set_ylim(-1.4, 1.4)
    ax.spines.get("top").set_visible(False)
    ax.spines.get("right").set_visible(False)
    return ax


def hc_column_pyramid(categories, values, palette=OKABE_ITO, ax=None):
    """Column pyramid — columns drawn as tapered pyramids."""
    ax = plt.gca() if ax is None else ax
    vals = np.asarray(values, float)
    xs = np.arange(len(cats := [str(c) for c in categories]))
    for i, (x, v) in enumerate(zip(xs, vals)):
        w = 0.7
        y0, y1 = 0.0, v
        tip_w = w * 0.12
        verts = [(x - w / 2, y0), (x - tip_w / 2, y1), (x + tip_w / 2, y1), (x + w / 2, y0)]
        ax.add_patch(Polygon(verts, closed=True, facecolor=palette[i % len(palette)],
                             alpha=0.9, edgecolor="white", lw=0.4))
    ax.set_xticks(xs); ax.set_xticklabels(cats, fontsize=5.5, rotation=30, ha="right")
    ax.set_ylabel("Value", fontsize=7)
    return _clean_spines(ax)


def hc_organization(pairs, labels=None, palette=OKABE_ITO, ax=None):
    """Organization chart — manager → employee tree with boxes."""
    ax = plt.gca() if ax is None else ax
    # build tree
    children = {}
    roots = []
    all_nodes = set()
    for mgr, emp in pairs:
        children.setdefault(mgr, []).append(emp)
        all_nodes.update([mgr, emp])
    for n in all_nodes:
        if not any(emp == n for _, emp in pairs):
            roots.append(n)
    depth = {}
    def _place(node, d):
        depth[node] = d
        for c in children.get(node, []):
            _place(c, d + 1)
    for r in roots:
        _place(r, 0)
    levels = {}
    for node, d in depth.items():
        levels.setdefault(d, []).append(node)
    pos = {}
    for d, nodes in levels.items():
        for i, nd in enumerate(nodes):
            pos[nd] = (d, -i / max(len(nodes) - 1, 1) + 0.5)
    max_x = max(depth.values())
    for mgr, emps in children.items():
        x0, y0 = pos[mgr]
        for emp in emps:
            x1, y1 = pos[emp]
            ax.plot([x0, x1], [y0 - 0.06, y1 + 0.06], color="0.6", lw=0.6, zorder=1)
    for i, (node, (x, y)) in enumerate(pos.items()):
        lbl = labels.get(node, str(node)) if labels else str(node)
        ax.add_patch(FancyBboxPatch((x - 0.09, y - 0.055), 0.18, 0.11,
                                    boxstyle="round,pad=0.008",
                                    facecolor=palette[i % len(palette)],
                                    edgecolor="white", lw=0.3, zorder=2))
        ax.text(x, y, lbl, ha="center", va="center", fontsize=4.6, color="white",
                zorder=3)
    ax.set_xlim(-0.25, max_x + 0.25); ax.set_ylim(-0.15, 1.05)
    ax.set_axis_off()
    return ax


def hc_annotated_chart(data, x=None, y=None, annotations=None, palette=OKABE_ITO,
                       ax=None):
    """Drawing / annotation demo — line chart with callout arrows.

    ``annotations``: list of dicts {"x": value, "text": str, "dx": 0, "dy": 15}.
    """
    ax = plt.gca() if ax is None else ax
    ys = np.asarray(data[y] if y else data.iloc[:, 0], float)
    xs = np.arange(len(ys)) if x is None else np.asarray(data[x], float)
    ax.plot(xs, ys, lw=1.3, color=palette[0])
    ax.fill_between(xs, ys, 0, color=palette[0], alpha=0.15, lw=0)
    for ann in annotations or []:
        ax.annotate(ann.get("text", ""),
                    xy=(ann["x"], ann.get("y", ys[np.argmin(np.abs(xs - ann["x"]))])),
                    xytext=(ann.get("dx", 0), ann.get("dy", 20)),
                    textcoords="offset points", fontsize=6.5,
                    arrowprops=dict(arrowstyle="-|>", color="0.25", lw=0.8),
                    bbox=dict(boxstyle="round,pad=0.25", fc="#fff8e1",
                              ec="0.6", lw=0.4))
    ax.set_xlabel(x or "Index", fontsize=7); ax.set_ylabel(y or "Value", fontsize=7)
    return _clean_spines(ax)


def hc_tilemap(matrix, labels=None, palette="viridis", ax=None, shape="hex",
               colorbar=True):
    """Tilemap — hexagon (or square) tiles coloured by value."""
    ax = plt.gca() if ax is None else ax
    m = np.asarray(matrix, float)
    rows, cols = m.shape
    vmin, vmax = np.nanmin(m), np.nanmax(m)
    norm = (m - vmin) / (vmax - vmin + 1e-12)
    cmap = plt.get_cmap(palette)
    if shape == "hex":
        # axial layout with slight stagger for a honeycomb look
        for r in range(rows):
            for c in range(cols):
                x = c * 0.87 + (0.435 if r % 2 else 0)
                y = r * 0.75
                hexg = np.deg2rad(np.arange(6) * 60 + 30)
                px, py = x + 0.5 * np.cos(hexg), y + 0.5 * np.sin(hexg)
                ax.add_patch(Polygon(np.c_[px, py], closed=True,
                                     facecolor=cmap(norm[r, c]),
                                     edgecolor="white", lw=0.3))
                if labels is not None:
                    ax.text(x, y, str(labels[r][c]) if isinstance(labels[r], (list, tuple)) else str(labels[r]),
                            ha="center", va="center", fontsize=4.5,
                            color="white" if norm[r, c] > 0.6 else "k")
    else:  # squares
        ax.imshow(m, cmap=palette, aspect="auto")
        if labels is not None:
            for r in range(rows):
                for c in range(cols):
                    ax.text(c, r, str(labels[r][c]) if isinstance(labels[r], (list, tuple)) else str(labels[r]),
                            ha="center", va="center", fontsize=5)
    ax.set_xlim(-0.5, cols * 0.87 + 0.1)
    ax.set_ylim(-0.4, rows * 0.75 + 0.1)
    ax.set(aspect="equal"); ax.set_axis_off()
    if colorbar:
        sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin, vmax))
        cb = ax.figure.colorbar(sm, ax=ax, fraction=0.04, pad=0.03)
        cb.ax.tick_params(labelsize=5.5)
    return ax


def hc_variwide(categories, values, widths, palette=OKABE_ITO, ax=None):
    """Variwide — columns whose width encodes a second variable."""
    ax = plt.gca() if ax is None else ax
    vals = np.asarray(values, float)
    ws = np.asarray(widths, float)
    ws_n = ws / ws.max() * 0.8
    xs = np.cumsum(ws_n) - ws_n / 2
    for i, (x, v, w) in enumerate(zip(xs, vals, ws_n)):
        ax.bar(x, v, width=w, color=palette[i % len(palette)], alpha=0.9,
               edgecolor="white", lw=0.3)
        ax.text(x, v + 0.02 * vals.max(), str(categories[i]), ha="center",
                fontsize=5, rotation=30)
    ax.set_xlim(-ws_n[0], xs[-1] + ws_n[-1])
    ax.set_ylabel("Value", fontsize=7)
    return _clean_spines(ax)


def hc_windbarb(x, y, direction, speed, ax=None, barb_len=1.0):
    """Windbarb chart — meteorological barbs for wind direction/speed.

    Barbs drawn as custom lines: shaft + one flag per 50 knots-equivalent
    unit and pennant ticks (simplified 5-unit representation).
    """
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    direction = np.asarray(direction, float); speed = np.asarray(speed, float)
    for xi, yi, deg, sp in zip(x, y, direction, speed):
        rad = np.deg2rad(deg)
        dx, dy = np.sin(rad), np.cos(rad)
        # shaft
        ax.plot([xi, xi + dx * barb_len], [yi, yi + dy * barb_len],
                color="0.25", lw=0.8)
        # pennants: one full flag per 5 units (simplified)
        n_full = int(sp // 5)
        for k in range(min(n_full, 3)):
            bx = xi + dx * barb_len * 0.8
            by = yi + dy * barb_len * 0.8
            # flag perpendicular
            px, py = -dy, dx
            ax.plot([bx, bx + px * 0.18], [by, by + py * 0.18],
                    color="0.25", lw=0.8)
            ax.plot([bx + px * 0.18, bx - dx * 0.12], [by + py * 0.18, by - dy * 0.12],
                    color="0.25", lw=0.8)
            barb_len -= 0.25
    ax.set_aspect("equal")
    return _clean_spines(ax)
