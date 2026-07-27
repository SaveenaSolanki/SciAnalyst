"""Advanced and composite visualisations."""

from __future__ import annotations
import numpy as np, pandas as pd
from scipy.spatial import ConvexHull
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse
from .style import OKABE_ITO

def state_compass(disease, healthy, drug_a, drug_b, combo_pred, combo_obs=None,
                  additive_exp=None, ax=None):
    """Perturbation State Compass — SynMol signature plot.
    
    Shows disease state, healthy target, drug vectors, additive expectation,
    and predicted/observed combination states in latent space.
    """
    if ax is None: ax = plt.gca()
    
    states = {
        "Disease": (disease, "o", "grey", 80),
        "Healthy": (healthy, "*", OKABE_ITO[2], 200),
        "Drug A": (drug_a, "^", OKABE_ITO[0], 100),
        "Drug B": (drug_b, "^", OKABE_ITO[1], 100),
    }
    if additive_exp is not None: states["Additive"] = (additive_exp, "s", "grey", 80)
    states["A+B (pred)"] = (combo_pred, "D", OKABE_ITO[4], 120)
    if combo_obs is not None: states["A+B (obs)"] = (combo_obs, "o", "k", 120)
    
    for name, (pos, marker, color, sz) in states.items():
        ax.scatter(pos[0], pos[1], s=sz, c=color, marker=marker, edgecolors="k", lw=0.5, zorder=5)
        ax.text(pos[0]+0.03, pos[1]+0.03, name, fontsize=6, fontweight="bold")
    
    # Vectors from disease
    vecs = [("Drug A", drug_a, OKABE_ITO[0]), ("Drug B", drug_b, OKABE_ITO[1]),
            ("A+B (pred)", combo_pred, OKABE_ITO[4])]
    if combo_obs is not None: vecs.append(("A+B (obs)", combo_obs, "k"))
    if additive_exp is not None: vecs.append(("Additive", additive_exp, "grey"))
    
    for name, vec, color in vecs:
        ax.annotate("", xy=vec, xytext=disease,
                   arrowprops=dict(arrowstyle="->", color=color, lw=1.5, connectionstyle="arc3,rad=0"))
    
    # Compute and annotate geometric quantities
    def norm(v): return np.sqrt(v[0]**2+v[1]**2)
    stats_text = (
        f"Rescue dist: {norm(combo_pred-healthy):.2f}\n"
        f"Best single: {min(norm(drug_a-healthy), norm(drug_b-healthy)):.2f}\n"
        f"Angle to healthy: {np.degrees(np.arctan2(combo_pred[1],combo_pred[0])-np.arctan2(healthy[1],healthy[0])):.0f}°"
    )
    ax.text(0.95, 0.05, stats_text, transform=ax.transAxes, fontsize=6,
           va="bottom", ha="right", family="monospace")
    ax.set_aspect("equal"); ax.spines[["top","right"]].set_visible(False)
    return ax

def embedding_scatter(X, y=None, marginal="density", ax=None):
    """Embedding scatter plot with marginal distributions."""
    if ax is None:
        fig = plt.figure(figsize=(89/25.4, 85/25.4))
        gs = fig.add_gridspec(2, 2, width_ratios=[1, 0.2], height_ratios=[0.2, 1], hspace=0.05, wspace=0.05)
        ax = fig.add_subplot(gs[1, 0])
        ax_top = fig.add_subplot(gs[0, 0], sharex=ax)
        ax_right = fig.add_subplot(gs[1, 1], sharey=ax)
        _has_marginals = True
    else:
        _has_marginals = False
    
    if y is not None:
        for g in np.unique(y):
            m = y == g
            ax.scatter(X[m,0], X[m,1], s=3, color=OKABE_ITO[int(g)%8], alpha=0.5, rasterized=True)
    else:
        ax.scatter(X[:,0], X[:,1], s=3, color=OKABE_ITO[0], alpha=0.5, rasterized=True)
    
    if _has_marginals and marginal:
        from scipy.stats import gaussian_kde
        for g in np.unique(y) if y is not None else [None]:
            subset = X[y==g] if y is not None else X
            for axi, dim in [(ax_top, 0), (ax_right, 1)]:
                kde = gaussian_kde(subset[:, dim])
                xg = np.linspace(subset[:, dim].min(), subset[:, dim].max(), 100)
                if dim == 0: axi.fill_between(xg, kde(xg), alpha=0.3); axi.plot(xg, kde(xg), lw=0.5)
                else: axi.fill_betweenx(xg, kde(xg), alpha=0.3); axi.plot(kde(xg), xg, lw=0.5)
                axi.set_yticks([]) if dim==0 else axi.set_xticks([])
                axi.spines[["top","right","left" if dim==0 else "bottom"]].set_visible(False)
    ax.spines[["top","right"]].set_visible(False)
    return ax

def circular_heatmap(values, ring_labels=None, ax=None):
    """Nested circular heatmap."""
    if ax is None: ax = plt.subplots(subplot_kw={"projection":"polar"})[1]
    n_rings, n_seg = len(values), len(values[0]) if hasattr(values[0], '__len__') else 12
    angles = np.linspace(0, 2*np.pi, n_seg, endpoint=False)
    for ri in range(n_rings):
        r_in, r_out = ri*0.12+0.1, (ri+1)*0.12+0.1
        vals = values[ri] if hasattr(values[ri], '__len__') else np.ones(n_seg)*values[ri]
        for si in range(n_seg):
            t1, t2 = angles[si], angles[si] + 2*np.pi/n_seg*0.8
            ax.bar(t1+t2/2, r_out-r_in, bottom=r_in, width=2*np.pi/n_seg*0.8,
                  color=plt.cm.viridis(vals[si]/max(vals) if max(vals)>0 else vals[si]),
                  edgecolor="grey", lw=0.2, alpha=0.85)
    ax.set_ylim(0, n_rings*0.12+0.15); ax.axis("off")
    return ax

def upset_plot(sets, max_intersections=10, ax=None):
    """Simplified UpSet plot."""
    if ax is None: ax = plt.gca()
    from itertools import combinations
    all_elements = list(set.union(*sets.values()))
    set_names = list(sets.keys())
    # Compute intersection sizes
    from collections import Counter
    counts = Counter()
    for mask in range(1, 1<<len(sets)):
        inter = set(all_elements)
        for i, s in enumerate(sets.values()):
            if mask>>i & 1: inter = inter & s
            else: inter = inter - s
        if inter: counts[mask] = len(inter)
    top = counts.most_common(max_intersections)
    for i, (mask, sz) in enumerate(top):
        ax.barh(i, sz, height=0.6, color=OKABE_ITO[min(i,7)], alpha=0.7, edgecolor="k", lw=0.3)
        ax.text(sz+0.2, i, str(sz), va="center", fontsize=5)
    ax.set_xlabel("Intersection size"); ax.invert_yaxis()
    ax.spines[["top","right"]].set_visible(False)
    return ax

def sankey_flow(stages, widths, ax=None):
    """Simple Sankey-style flow diagram."""
    if ax is None: ax = plt.gca()
    n = len(stages)
    for i, (stage, w) in enumerate(zip(stages, widths)):
        x = i / (n-1) if n>1 else 0.5
        ys = np.linspace(0, 1, max(w, 2))
        ax.scatter(np.full(len(ys), x), ys, s=max(w, 3), color=OKABE_ITO[min(i,7)], alpha=0.6)
        ax.text(x, -0.05, stage, ha="center", fontsize=6, rotation=30)
    ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.1, 1.1); ax.axis("off")
    return ax

def evidence_network(edges, node_labels, ax=None):
    """Simple evidence confidence network."""
    if ax is None: ax = plt.gca()
    try:
        import networkx as nx
        G = nx.Graph()
        for s, t, w, col in edges: G.add_edge(s, t, weight=w, color=col)
        for n, lbl in node_labels.items():
            if n in G: G.nodes[n]["label"] = lbl
        pos = nx.spring_layout(G, seed=42, k=0.5)
        colors = [G[u][v]["color"] for u,v in G.edges()]
        widths = [G[u][v]["weight"]*2 for u,v in G.edges()]
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=40, node_color=OKABE_ITO[0], alpha=0.8)
        nx.draw_networkx_edges(G, pos, ax=ax, width=widths, edge_color=colors, alpha=0.6)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=5)
        ax.axis("off")
    except ImportError:
        ax.text(0.5, 0.5, "Install networkx", ha="center", va="center")
    return ax

def molecular_attribution(atoms, bonds, importances, ax=None):
    """Molecular attribution map."""
    if ax is None: ax = plt.gca()
    for i,j in bonds:
        ax.plot([atoms[i,0],atoms[j,0]],[atoms[i,1],atoms[j,1]],color="grey",lw=1.5,zorder=1)
    sc = ax.scatter(atoms[:,0], atoms[:,1], s=importances*300+50,
                   c=importances, cmap="RdBu_r", vmin=-1, vmax=1,
                   edgecolors="k", lw=0.5, zorder=2)
    ax.set_aspect("equal"); ax.axis("off")
    return ax
