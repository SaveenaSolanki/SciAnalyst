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
    # correlation & clustering
    "sc_corr_circle", "sc_dendrogram",
    # contour & surface
    "sc_contour", "sc_contourf", "sc_contour3", "sc_surf", "sc_surfl",
    "sc_mesh", "sc_meshc", "sc_meshz", "sc_fcontour", "sc_pcolor",
    # directional & vector
    "sc_quiver3", "sc_compass", "sc_feather", "sc_polarscatter",
    "sc_polarhistogram", "sc_fpolarplot",
    # data distribution & discrete
    "sc_histogram2", "sc_binscatter", "sc_swarmchart", "sc_stem3",
    # shapes & animation
    "sc_fill", "sc_comet", "sc_comet3",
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


# ===========================================================================
# Correlation & clustering (requested additions)
# ===========================================================================

def sc_corr_circle(loadings, var_labels=None, pcx=0, pcy=1, palette=OKABE_ITO, ax=None):
    """Correlation circle (PCA/FA biplot) — each variable is a vector; the
    length encodes its loading, the angle the correlation between variables.
    Pass a (variables x PCs) loadings matrix."""
    ax = plt.gca() if ax is None else ax
    L = np.asarray(loadings, float)
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th), np.sin(th), color="0.75", lw=0.8)
    ax.plot([-1.15, 1.15], [0, 0], color="0.85", lw=0.5)
    ax.plot([0, 0], [-1.15, 1.15], color="0.85", lw=0.5)
    for i in range(L.shape[0]):
        x, y = L[i, pcx], L[i, pcy]
        c = palette[i % len(palette)]
        ax.annotate("", xy=(x, y), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.2))
        lab = var_labels[i] if var_labels else f"V{i + 1}"
        ax.annotate(lab, (x, y), xytext=(x * 1.12, y * 1.12), fontsize=6, color=c, ha="center")
    ax.axhline(0, color="0.3", lw=0.6); ax.axvline(0, color="0.3", lw=0.6)
    ax.set_xlim(-1.35, 1.35); ax.set_ylim(-1.35, 1.35)
    ax.set(aspect="equal")
    ax.set_xlabel(f"PC{pcx + 1}", fontsize=7); ax.set_ylabel(f"PC{pcy + 1}", fontsize=7)
    return _clean(ax)


def sc_dendrogram(matrix_or_linkage, labels=None, method="ward", ax=None,
                  color_threshold=0.7, show_leaf_counts=True):
    """Hierarchical clustering dendrogram (scipy.cluster.hierarchy)."""
    from scipy.cluster.hierarchy import linkage, dendrogram
    ax = plt.gca() if ax is None else ax
    X = np.asarray(matrix_or_linkage, float)
    if X.shape[1] == 4 and X.ndim == 2:      # already a linkage matrix
        Z = X
    else:
        Z = linkage(X, method=method)
    dendrogram(Z, labels=labels, ax=ax, color_threshold=color_threshold * np.max(Z[:, 2]),
               leaf_rotation=90, leaf_font_size=5.5)
    ax.set_ylabel("Distance", fontsize=7)
    for s in ("top", "right"):
        sp = ax.spines.get(s)
        if sp is not None:
            sp.set_visible(False)
    return ax


# ===========================================================================
# Contour & surface plots
# ===========================================================================

def _zof(X, Y, Z=None, fun=None):
    if Z is None and fun is not None:
        Z = fun(X, Y)
    return np.asarray(X, float), np.asarray(Y, float), np.asarray(Z, float)


def sc_contour(X, Y, Z, levels=12, palette="viridis", ax=None, fun=None):
    """Contour plot — lines of equal value (MATLAB `contour`)."""
    ax = plt.gca() if ax is None else ax
    X, Y, Z = _zof(X, Y, Z, fun)
    C = ax.contour(X, Y, Z, levels=levels, cmap=palette, linewidths=0.7)
    ax.clabel(C, inline=True, fontsize=5, fmt="%1.1f")
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


def sc_contourf(X, Y, Z, levels=100, palette="viridis", ax=None, fun=None):
    """Filled contour plot (MATLAB `contourf`)."""
    ax = plt.gca() if ax is None else ax
    X, Y, Z = _zof(X, Y, Z, fun)
    cs = ax.contourf(X, Y, Z, levels=levels, cmap=palette)
    cb = ax.figure.colorbar(cs, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


def sc_contour3(X, Y, Z, levels=12, palette="viridis", ax=None, fun=None):
    """3-D contour plot (MATLAB `contour3`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.contour(X, Y, Z, levels=levels, cmap=palette, linewidths=0.6)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_surf(X, Y, Z, palette="viridis", ax=None, fun=None, alpha=0.95):
    """Surface plot with grid lines (MATLAB `surf`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.plot_surface(X, Y, Z, cmap=palette, alpha=alpha, edgecolor="0.6", lw=0.15,
                    rstride=1, cstride=1)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_surfl(X, Y, Z, palette="plasma", ax=None, fun=None, vmin=0.25):
    """Surface plot with colormap-based lighting (MATLAB `surfl`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.plot_surface(X, Y, Z, cmap=palette, alpha=1.0, edgecolor="none",
                    rstride=1, cstride=1)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_mesh(X, Y, Z, palette="viridis", ax=None, fun=None):
    """Wireframe mesh plot (MATLAB `mesh`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.plot_wireframe(X, Y, Z, cmap=palette, linewidth=0.4)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_meshc(X, Y, Z, palette="viridis", ax=None, fun=None):
    """Mesh with a contour on the bottom plane (MATLAB `meshc`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.plot_wireframe(X, Y, Z, color="#1f2937", linewidth=0.4)
    offset = Z.min() - 0.1 * (Z.max() - Z.min())
    ax.contour(X, Y, Z, zdir="z", offset=offset, cmap=palette, linewidths=0.5)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_meshz(X, Y, Z, palette="viridis", ax=None, fun=None):
    """Mesh surface plot with a curtain (MATLAB `meshz`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    X, Y, Z = _zof(X, Y, Z, fun)
    ax.plot_wireframe(X, Y, Z, color="#1f2937", linewidth=0.4)
    z0 = Z.min()
    for i in range(X.shape[0] - 1):
        for j in range(X.shape[1] - 1):
            quad = [[X[i, j], Y[i, j], z0], [X[i + 1, j], Y[i + 1, j], z0],
                    [X[i + 1, j + 1], Y[i + 1, j + 1], z0], [X[i, j + 1], Y[i, j + 1], z0]]
            ax.add_collection3d(Poly3DCollection([quad], facecolor="#6366f1",
                                                 alpha=0.18, edgecolor="none"))
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_fcontour(fun, xmin, xmax, ymin, ymax, ax=None, levels=12, palette="viridis"):
    """Contour plot of a function (MATLAB `fcontour`)."""
    ax = plt.gca() if ax is None else ax
    xs = np.linspace(xmin, xmax, 100)
    ys = np.linspace(ymin, ymax, 100)
    X, Y = np.meshgrid(xs, ys)
    Z = fun(X, Y)
    ax.contour(X, Y, Z, levels=levels, cmap=palette, linewidths=0.7)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


def sc_pcolor(X, Y, Z, palette="viridis", ax=None, fun=None):
    """Pseudocolor / colored cell plot (MATLAB `pcolor`)."""
    ax = plt.gca() if ax is None else ax
    X, Y, Z = _zof(X, Y, Z, fun)
    pc = ax.pcolormesh(X, Y, Z, cmap=palette, shading="auto")
    cb = ax.figure.colorbar(pc, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


# ===========================================================================
# Directional & vector plots
# ===========================================================================

def sc_quiver3(x, y, z, u, v, w, palette=OKABE_ITO, ax=None):
    """3-D quiver / vector plot (MATLAB `quiver3`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    ax.quiver(x, y, z, u, v, w, color=palette[0], alpha=0.7, arrow_length_ratio=0.2)
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


def sc_compass(u, v, palette=OKABE_ITO, ax=None):
    """Compass plot — vectors from the origin in polar coordinates (MATLAB `compass`)."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    u = np.asarray(u, float); v = np.asarray(v, float)
    ang = np.arctan2(v, u)
    mag = np.hypot(u, v)
    ax.bar(ang, mag, width=0.3, color=[palette[i % len(palette)] for i in range(len(mag))],
           alpha=0.85, edgecolor="white", lw=0.3)
    ax.set_ylim(0, mag.max() * 1.1)
    return ax


def sc_feather(u, v, palette=OKABE_ITO, ax=None):
    """Feather plot — arrows with a common origin spaced on the x-axis (MATLAB `feather`)."""
    ax = plt.gca() if ax is None else ax
    u = np.asarray(u, float); v = np.asarray(v, float)
    xs = np.arange(len(u))
    ax.quiver(xs, np.zeros(len(u)), u, v, color=palette[0], alpha=0.85,
              width=0.004, angles="xy", scale_units="xy", scale=1)
    ax.set_xlabel("Index", fontsize=7); ax.set_ylabel("Magnitude", fontsize=7)
    return _clean(ax)


def sc_polarscatter(theta, rho, palette=OKABE_ITO, ax=None, s=30, c=None):
    """Scatter plot in polar coordinates (MATLAB `polarscatter`)."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    theta = np.asarray(theta, float); rho = np.asarray(rho, float)
    ax.scatter(theta, rho, s=s, color=c or palette[0], alpha=0.8, edgecolor="white", lw=0.3)
    ax.set_rlabel_position(-22.5)
    ax.grid(True, lw=0.3, alpha=0.5)
    return ax


def sc_polarhistogram(theta, bins=16, palette=OKABE_ITO, ax=None):
    """Histogram in polar coordinates / rose plot (MATLAB `polarhistogram`)."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    theta = np.asarray(theta, float)
    counts, edges = np.histogram(theta, bins=bins)
    ax.bar(edges[:-1], counts, width=2 * np.pi / bins * 0.9,
           color=palette[0], alpha=0.85, edgecolor="white", lw=0.3)
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    ax.grid(True, lw=0.3, alpha=0.5)
    return ax


def sc_fpolarplot(fun, palette=OKABE_ITO, ax=None, tmin=0, tmax=2 * np.pi, n=400):
    """Polar line plot of a function (MATLAB `fpolarplot`)."""
    if ax is None:
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
    t = np.linspace(tmin, tmax, n)
    try:
        r = fun(t)
    except TypeError:
        r = np.array([fun(ti) for ti in t])
    ax.plot(t, np.clip(r, 1e-6, None), lw=1.3, color=palette[0])
    ax.grid(True, lw=0.3, alpha=0.5)
    return ax


# ===========================================================================
# Data-distribution & discrete-data plots
# ===========================================================================

def sc_histogram2(x, y, bins=20, palette="viridis", ax=None):
    """2-D bivariate histogram (MATLAB `histogram2` / `heatscatter`)."""
    ax = plt.gca() if ax is None else ax
    h, xe, ye, im = ax.hist2d(np.asarray(x, float), np.asarray(y, float), bins=bins, cmap=palette)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


def sc_binscatter(x, y, bins=20, palette="viridis", ax=None):
    """Binned scatter plot (MATLAB `binscatter`)."""
    ax = plt.gca() if ax is None else ax
    x = np.asarray(x, float); y = np.asarray(y, float)
    H, xedges, yedges = np.histogram2d(x, y, bins=bins)
    X, Y = np.meshgrid(xedges, yedges)
    pc = ax.pcolormesh(X, Y, H.T, cmap=palette, shading="auto")
    cb = ax.figure.colorbar(pc, ax=ax, fraction=0.046, pad=0.03)
    cb.ax.tick_params(labelsize=5.5)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    return _clean(ax)


def sc_swarmchart(x, y, palette=OKABE_ITO, ax=None, jitter=0.12, s=18):
    """Swarm chart — beeswarm points per category (MATLAB `swarmchart`)."""
    ax = plt.gca() if ax is None else ax
    y = np.asarray(y, float)
    cats = [str(c) for c in np.unique(x)]
    rng = np.random.default_rng(2024)
    for i, c in enumerate(cats):
        m = np.asarray(x).astype(str) == c
        j = rng.normal(0, jitter, m.sum())
        ax.scatter(np.full(m.sum(), i) + j, y[m], s=s, color=palette[i % len(palette)],
                   alpha=0.8, edgecolor="white", lw=0.3)
    ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats, fontsize=6)
    ax.set_ylabel("value", fontsize=7)
    return _clean(ax)


def sc_stem3(x, y, z, palette=OKABE_ITO, ax=None):
    """3-D stem plot (MATLAB `stem3`)."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    ax.stem(np.asarray(x, float), np.asarray(y, float), np.asarray(z, float),
            linefmt=palette[0], markerfmt="o", basefmt=" ")
    ax.set_xlabel("x", fontsize=6); ax.set_ylabel("y", fontsize=6); ax.set_zlabel("z", fontsize=6)
    ax.tick_params(labelsize=5)
    return ax


# ===========================================================================
# Shapes & animation
# ===========================================================================

def sc_fill(x, y, palette=OKABE_ITO, ax=None):
    """Filled 2-D polygon (MATLAB `fill`)."""
    ax = plt.gca() if ax is None else ax
    ax.fill(np.asarray(x, float), np.asarray(y, float), color=palette[0], alpha=0.6)
    ax.set_xlabel("x", fontsize=7); ax.set_ylabel("y", fontsize=7)
    ax.set_aspect("equal")
    return _clean(ax)


def sc_comet(x, y, palette=OKABE_ITO, ax=None, interval=40, tail=15):
    """2-D comet animation (MATLAB `comet`) — returns FuncAnimation."""
    from matplotlib.animation import FuncAnimation
    if ax is None:
        fig, ax = plt.subplots()
    else:
        fig = ax.figure
    x = np.asarray(x, float); y = np.asarray(y, float)
    (line,) = ax.plot([], [], lw=1.4, color=palette[0])
    (head,) = ax.plot([], [], "o", ms=5, color=palette[0])
    ax.set_xlim(x.min() - 0.1 * (x.max() - x.min()), x.max() + 0.1 * (x.max() - x.min()))
    ax.set_ylim(y.min() - 0.1 * (y.max() - y.min()), y.max() + 0.1 * (y.max() - y.min()))
    _clean(ax)

    def upd(i):
        s = max(0, i - tail)
        line.set_data(x[s:i], y[s:i])
        head.set_data([x[i]], [y[i]])
        return line, head

    return FuncAnimation(fig, upd, frames=len(x), interval=interval, blit=True)


def sc_comet3(x, y, z, palette=OKABE_ITO, ax=None, interval=40, tail=20):
    """3-D comet animation (MATLAB `comet3`) — returns FuncAnimation."""
    from matplotlib.animation import FuncAnimation
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    if ax is None:
        fig = plt.gcf(); ax = fig.add_subplot(111, projection="3d")
    else:
        fig = ax.figure
    x = np.asarray(x, float); y = np.asarray(y, float); z = np.asarray(z, float)
    (line,) = ax.plot([], [], [], lw=1.2, color=palette[0])
    ax.set_xlim(x.min(), x.max()); ax.set_ylim(y.min(), y.max()); ax.set_zlim(z.min(), z.max())

    def upd(i):
        s = max(0, i - tail)
        line.set_data(x[s:i], y[s:i]); line.set_3d_properties(z[s:i])
        return (line,)

    return FuncAnimation(fig, upd, frames=len(x), interval=interval, blit=True)
