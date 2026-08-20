"""MATLAB-class line & anchor charts (log/semi-log, function plotting,
stairs, stacked, ribbon, spy, dual-axis, stem) — as SciAnalyst ``sc_*``
functions with publication typography and CVD-safe palettes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import FuncFormatter

from .palette import OKABE_ITO
from .figure import figure, save

__all__ = [
    "sc_loglog", "sc_semilogx", "sc_semilogy", "sc_fplot", "sc_fplot3",
    "sc_stairs", "sc_stackplot", "sc_spy", "sc_ribbon", "sc_plotyy", "sc_stem",
]


def _clean(ax, hide=("top", "right")):
    for s in hide:
        sp = ax.spines.get(s)
        if sp is not None:
            sp.set_visible(False)
    return ax


def _series(data, series=None, y=None):
    if series is not None and series in (data.columns if hasattr(data, "columns") else []):
        names = list(data[series].dropna().unique())
        return names, {g: data[data[series] == g] for g in names}
    return ["Value"], {"Series": data}


def sc_loglog(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Log-log plot — both axes logarithmic (power-law relationships)."""
    ax = plt.gca() if ax is None else ax
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(g)) if x is None else np.asarray(g[x], float)
        ax.loglog(xs, ys, "-o", ms=3, lw=1.1, color=palette[i % len(palette)], label=name)
    ax.grid(True, which="both", lw=0.2, alpha=0.4)
    ax.set_xlabel(x or "x (log)", fontsize=7); ax.set_ylabel(y or "y (log)", fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean(ax)


def sc_semilogx(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Semi-log x plot — logarithmic x-axis, linear y-axis."""
    ax = plt.gca() if ax is None else ax
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(g)) if x is None else np.asarray(g[x], float)
        ax.semilogx(xs, ys, "-o", ms=3, lw=1.1, color=palette[i % len(palette)], label=name)
    ax.grid(True, which="both", lw=0.2, alpha=0.4)
    ax.set_xlabel(x or "x (log)", fontsize=7); ax.set_ylabel(y or "y", fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean(ax)


def sc_semilogy(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Semi-log y plot — linear x-axis, logarithmic y-axis (exponential decay)."""
    ax = plt.gca() if ax is None else ax
    names, groups = _series(data, series, y)
    for i, (name, g) in enumerate(groups.items()):
        ys = np.asarray(g[y] if y else g.iloc[:, 0], float)
        xs = np.arange(len(g)) if x is None else np.asarray(g[x], float)
        ax.semilogy(xs, ys, "-o", ms=3, lw=1.1, color=palette[i % len(palette)], label=name)
    ax.grid(True, which="both", lw=0.2, alpha=0.4)
    ax.set_xlabel(x or "x", fontsize=7); ax.set_ylabel(y or "y (log)", fontsize=7)
    if len(names) > 1: ax.legend(fontsize=6, frameon=False)
    return _clean(ax)


def sc_fplot(fun, xmin, xmax, palette=OKABE_ITO, ax=None, points=400, label="f(x)"):
    """Function plot — evaluate and draw ``fun`` over [xmin, xmax]."""
    ax = plt.gca() if ax is None else ax
    xs = np.linspace(xmin, xmax, points)
    try:
        ys = fun(xs)
    except (TypeError, ValueError):
        ys = np.array([fun(x) for x in xs])
    ax.plot(xs, ys, lw=1.4, color=palette[0], label=label)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel(label, fontsize=7)
    ax.legend(fontsize=6, frameon=False)
    return _clean(ax)


def sc_fplot3(fun, tmin, tmax, palette=OKABE_ITO, ax=None, n=100):
    """3D parametric function plot over parameter t in [a,b], points at z=c."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    t = np.linspace(tmin, tmax, n)
    pts = np.array([fun(ti) for ti in t])
    ax.plot(pts[:, 0], pts[:, 1], pts[:, 2], lw=1.2, color=palette[0])
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_stairs(y, edges=None, palette=OKABE_ITO, ax=None, fill=True):
    """Stairstep plot — a series held between sample times (step trace)."""
    ax = plt.gca() if ax is None else ax
    y = np.asarray(y, float)
    if edges is None:
        edges = np.arange(len(y) + 1)
    ax.step(edges, np.r_[y, y[-1]], where="post", lw=1.2, color=palette[0])
    if fill:
        ax.fill_between(edges, np.r_[y, y[-1]], step="post", color=palette[0], alpha=0.25, lw=0)
    ax.set_xlabel("Sample", fontsize=7); ax.set_ylabel("Value", fontsize=7)
    return _clean(ax)


def sc_stackplot(data, x=None, y=None, series=None, palette=OKABE_ITO, ax=None):
    """Stacked area plot — cumulative series over x (like MATLAB stackplot)."""
    ax = plt.gca() if ax is None else ax
    names, groups = _series(data, series, y)
    ys = [np.asarray(g[y] if y else g.iloc[:, 0], float) for _, g in groups.items()]
    xs = np.arange(len(ys[0])) if x is None else np.asarray(data[x].drop_duplicates().values, float)
    ax.stackplot(xs, ys, labels=names, colors=palette[:len(ys)], alpha=0.8)
    ax.legend(fontsize=6, frameon=False, loc="upper left")
    ax.set_xlabel(x or "x", fontsize=7); ax.set_ylabel(y or "Value", fontsize=7)
    return _clean(ax)


def sc_spy(matrix, palette=OKABE_ITO, ax=None, markersize=3):
    """Spy plot — shows the sparsity pattern of a matrix (nonzero entries)."""
    ax = plt.gca() if ax is None else ax
    m = np.asarray(matrix)
    nz = np.argwhere(m != 0)
    ax.scatter(nz[:, 1], m.shape[0] - 1 - nz[:, 0], s=markersize, color=palette[0], lw=0)
    ax.set_xlim(-0.5, m.shape[1] - 0.5); ax.set_ylim(-0.5, m.shape[0] - 0.5)
    ax.set_xlabel("Column", fontsize=7); ax.set_ylabel("Row", fontsize=7)
    ax.set_aspect("equal")
    return _clean(ax)


def sc_ribbon(x, y1, y2=None, palette=OKABE_ITO, ax=None):
    """Ribbon plot — 3D ribbons of a curve evolving in a second dimension (y2)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    x = np.asarray(x, float); y1 = np.asarray(y1, float)
    if y2 is None:
        y2 = np.linspace(-0.5, 0.5, len(x))
    verts = np.array([[xi, yi, 0] for xi, yi in zip(x, y1)] +
                     [[xi, yi, 1] for xi, yi in zip(x, y2)])
    # build ribbon quads between consecutive x along z=0..1
    coll = []
    for i in range(len(x) - 1):
        quad = [verts[i], verts[i + 1], verts[len(x) + i + 1], verts[len(x) + i]]
        coll.append(Poly3DCollection([quad], facecolor=palette[0], alpha=0.5, edgecolor="white", linewidths=0.2))
    for c in coll:
        ax.add_collection3d(c)
    ax.set_xlabel("x", fontsize=6); ax.set_ylim(y1.min() - 0.5, y1.max() + 0.5); ax.set_zlim(0, 1)
    ax.tick_params(labelsize=5)
    return ax


def sc_plotyy(x, y1, y2, labels=None, palette=OKABE_ITO, ax=None):
    """Dual-y-axis plot (MATLAB plotyy) — two series on left/right axes."""
    ax = plt.gca() if ax is None else ax
    ax2 = ax.twinx()
    x = np.asarray(x, float)
    ax.plot(x, np.asarray(y1, float), "-o", ms=3, lw=1.2, color=palette[0],
            label=(labels[0] if labels else "Series 1"))
    ax2.plot(x, np.asarray(y2, float), "-s", ms=3, lw=1.2, color=palette[6],
             label=(labels[1] if labels else "Series 2"))
    for a in (ax, ax2):
        a.spines.get("top").set_visible(False); a.tick_params(labelsize=6)
    ax.set_ylabel(labels[0] if labels else "Left axis", fontsize=7)
    ax2.set_ylabel(labels[1] if labels else "Right axis", fontsize=7)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=6, frameon=False, loc="upper left")
    return ax


def sc_stem(x, y, palette=OKABE_ITO, ax=None):
    """Stem plot — discrete values with stems to a baseline (MATLAB stem)."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    ax.hlines(0, x.min(), x.max(), color="0.85", lw=0.6)
    markerline, stemlines, baseline = ax.stem(x, y, linefmt=palette[0], markerfmt=f"C0o", basefmt=" ")
    plt.setp(stemlines, lw=0.8, alpha=0.8)
    plt.setp(markerline, markersize=4)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("Value", fontsize=7)
    return _clean(ax)
