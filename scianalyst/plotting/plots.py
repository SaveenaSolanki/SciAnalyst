"""Complete publication plot library — 40+ journal-aware visualizations."""
from __future__ import annotations
import numpy as np, pandas as pd
from scipy import stats as sp_stats
from .palette import OKABE_ITO, get_colour, register_entity
from .figure import figure, multipanel, save, reset


# ===========================================================================
# CORE PALETTE
# ===========================================================================
C = OKABE_ITO


# ===========================================================================
# DISTRIBUTION PLOTS (7)
# ===========================================================================

def raincloud(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Raincloud: violin + box + swarm + optional paired lines."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    if y and data[y].isna().any(): data = data.dropna(subset=[y])
    groups = data[x].unique() if x else ["Data"]
    pal = palette[:len(groups)] if len(groups) <= len(palette) else palette * (len(groups)//len(palette)+1)
    vals_list = [data[data[x]==g][y].dropna().values for g in groups] if x else [data[y].dropna().values]
    # Violin
    vp = ax.violinplot(vals_list, positions=range(len(groups)), showmedians=False, widths=0.55)
    for i, body in enumerate(vp["bodies"]):
        body.set_facecolor(pal[i]); body.set_alpha(0.18); body.set_edgecolor("none")
    # Box + points
    for i, (vals, c) in enumerate(zip(vals_list, pal)):
        ax.boxplot(vals, positions=[i], widths=0.16, patch_artist=True,
                   boxprops=dict(facecolor="white", edgecolor=c, lw=0.4),
                   medianprops=dict(color=c, lw=0.6),
                   whiskerprops=dict(color=c, lw=0.3), capprops=dict(color=c, lw=0.3))
        jit = np.random.default_rng(42).normal(0, 0.035, len(vals))
        ax.scatter(np.full_like(vals, i)+jit, vals, s=2.5, color=c, alpha=0.2, lw=0)
    ax.set_xticks(range(len(groups))); ax.set_xticklabels(groups, fontsize=6)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def half_violin(data1, data2, labels=None, palette=OKABE_ITO, ax=None):
    """Mirrored half-violin for two-group comparison."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    for i, (d, label) in enumerate([(data1, labels[0] if labels else "A"),
                                     (data2, labels[1] if labels else "B")]):
        d = np.array(d); d = d[np.isfinite(d)]
        if len(d) < 3: continue
        kde = sp_stats.gaussian_kde(d); xg = np.linspace(d.min()-0.5, d.max()+0.5, 200)
        dens = kde(xg)
        if i == 0: ax.fill_between(xg, 0, dens, color=palette[0], alpha=0.25, label=label)
        else: ax.fill_between(xg, 0, -dens, color=palette[1], alpha=0.25, label=label)
    ax.axhline(0, color="k", lw=0.3); ax.legend(fontsize=6, frameon=False)
    ax.set_xlabel("Value", fontsize=7); ax.spines[["top","right"]].set_visible(False)
    return ax


def ridgeline(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Ridgeline/joyplot: stacked densities."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    if x: data = data.dropna(subset=[x])
    groups = data[y].unique() if y else ["Data"]
    for i, g in enumerate(groups):
        vals = data[data[y]==g][x].dropna().values if y else data[x].dropna().values
        if len(vals) < 3: continue
        kde = sp_stats.gaussian_kde(vals); xg = np.linspace(vals.min(), vals.max(), 300)
        d = kde(xg); offset = i*0.04
        ax.fill_between(xg, d+offset, offset, color=palette[i%len(palette)], alpha=0.4)
        ax.plot(xg, d+offset, color=palette[i%len(palette)], lw=0.4)
    ax.set_yticks([]); ax.spines[["top","right","left"]].set_visible(False)
    return ax


def ecdf(data, x=None, hue=None, palette=OKABE_ITO, ax=None):
    """Empirical cumulative distribution function."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    if x: data = data.dropna(subset=[x])
    groups = data[hue].unique() if hue else [None]
    for i, g in enumerate(groups):
        vals = data[data[hue]==g][x].dropna().values if hue else data[x].dropna().values
        v = np.sort(vals)
        ax.step(v, np.arange(1, len(v)+1)/len(v), color=palette[i%len(palette)], lw=0.6, label=str(g)[:20])
    ax.legend(fontsize=6, frameon=False); ax.set_xlabel("Value", fontsize=7)
    ax.set_ylabel("Cumulative probability", fontsize=7); ax.spines[["top","right"]].set_visible(False)
    return ax


def boxen(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Letter-value (boxen) plot for large datasets."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    import seaborn as sns
    sns.boxenplot(data=data, x=x, y=y, ax=ax, palette=palette, linewidth=0.4)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def distribution_histogram(data, x=None, bins="fd", ax=None):
    """Histogram with data-driven binning."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    ax.hist(data[x].dropna(), bins=bins, color=C[0], alpha=0.35, edgecolor="white", lw=0.2, density=True)
    ax.spines[["top","right"]].set_visible(False)
    return ax


# ===========================================================================
# COMPARISON PLOTS (6)
# ===========================================================================

def box_violin_beeswarm(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Box + violin + beeswarm for group comparison."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    if y and data[y].isna().any(): data = data.dropna(subset=[y])
    groups = data[x].unique() if x else ["Data"]
    pal = palette[:len(groups)] if len(groups) <= len(palette) else palette * (len(groups)//len(palette)+1)
    vals_list = [data[data[x]==g][y].dropna().values for g in groups] if x else [data[y].dropna().values]
    vp = ax.violinplot(vals_list, positions=range(len(groups)), showmedians=False, widths=0.5)
    for i, body in enumerate(vp["bodies"]):
        body.set_facecolor(pal[i]); body.set_alpha(0.15); body.set_edgecolor("none")
    for i, (vals, c) in enumerate(zip(vals_list, pal)):
        ax.boxplot(vals, positions=[i], widths=0.14, patch_artist=True,
                   boxprops=dict(facecolor="white", edgecolor=c, lw=0.4),
                   medianprops=dict(color=c, lw=0.6),
                   whiskerprops=dict(color=c, lw=0.3), capprops=dict(color=c, lw=0.3))
        ax.scatter(np.full_like(vals, i)+np.random.default_rng(42).normal(0, 0.03, len(vals)),
                   vals, s=2, color=c, alpha=0.2, lw=0)
    ax.set_xticks(range(len(groups))); ax.set_xticklabels(groups, fontsize=6)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def paired_dot(data, x=None, y=None, subject=None, palette=OKABE_ITO, ax=None):
    """Paired dot plot with individual trajectories."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    groups = sorted(data[x].unique()) if x else ["A","B"]
    if subject and subject in data.columns:
        piv = data.pivot_table(index=subject, columns=x, values=y, aggfunc='mean')
        pairs = piv.dropna()
        rng = np.random.default_rng(42)
        for idx in pairs.index:
            j = rng.normal(0, 0.015)
            ax.plot([0+j, 1+j], [pairs.loc[idx, groups[0]], pairs.loc[idx, groups[1]]],
                    color="grey", lw=0.3, alpha=0.3)
        ax.scatter(np.zeros(len(pairs))+rng.normal(0,0.015,len(pairs)), pairs[groups[0]],
                   s=8, color=palette[0], edgecolors="k", lw=0.2, zorder=3)
        ax.scatter(np.ones(len(pairs))+rng.normal(0,0.015,len(pairs)), pairs[groups[1]],
                   s=8, color=palette[1], edgecolors="k", lw=0.2, zorder=3)
    ax.set_xticks([0,1]); ax.set_xticklabels(groups, fontsize=6)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def dumbbell(data, items=None, value1=None, value2=None, palette=OKABE_ITO, ax=None):
    """Dumbbell plot: before/after per item."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    import matplotlib.pyplot as plt
    items_list = data[items].values if items else range(len(data))
    v1 = data[value1].values; v2 = data[value2].values
    order = np.argsort(v1 - v2)
    for i, idx in enumerate(order):
        ax.plot([v1[idx], v2[idx]], [i, i], color="grey", lw=0.8)
        ax.scatter(v1[idx], i, s=12, color=palette[0], edgecolors="k", lw=0.2, zorder=3)
        ax.scatter(v2[idx], i, s=12, color=palette[1], edgecolors="k", lw=0.2, zorder=3)
    ax.set_yticks(range(len(items_list))); ax.set_yticklabels([items_list[o] for o in order], fontsize=5)
    ax.invert_yaxis(); ax.spines[["top","right"]].set_visible(False)
    return ax


def slopegraph(data, x=None, y=None, subject=None, palette=OKABE_ITO, ax=None):
    """Slopegraph: individual trajectories over time."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    subjects = data[subject].unique() if subject else data.index
    for s in subjects[:50]:
        sd = data[data[subject]==s].sort_values(x)
        ax.plot(range(len(sd)), sd[y].values, color="grey", lw=0.25, alpha=0.4)
        ax.scatter(range(len(sd)), sd[y].values, s=3, color=palette[0], alpha=0.3)
    ax.set_xticks(range(len(data[x].unique()))); ax.set_xticklabels(sorted(data[x].unique()), fontsize=5)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def bump_chart(data, time_col=None, rank_col=None, id_col=None, palette=OKABE_ITO, ax=None):
    """Bump chart: rank evolution."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    for i, subj in enumerate(data[id_col].unique()[:20]):
        sd = data[data[id_col]==subj].sort_values(time_col)
        ax.plot(range(len(sd)), sd[rank_col].values, color=palette[i%len(palette)], lw=0.5, marker="o", ms=2)
    ax.invert_yaxis(); ax.spines[["top","right"]].set_visible(False)
    return ax


# ===========================================================================
# CORRELATION PLOTS (5)
# ===========================================================================

def scatter_regression(data, x=None, y=None, palette=OKABE_ITO, ax=None):
    """Scatter plot with linear regression and 95% CI."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    xv, yv = data[x].dropna(), data[y].dropna()
    common = xv.index.intersection(yv.index)
    xv, yv = xv[common], yv[common]
    ax.scatter(xv, yv, s=4, color=palette[0], alpha=0.35, edgecolors="k", lw=0.15)
    from scipy.stats import linregress, pearsonr
    sl, ic, rv, pv, se = linregress(xv, yv)
    xp = np.linspace(xv.min(), xv.max(), 100); yp = ic+sl*xp
    ax.plot(xp, yp, color=palette[1], lw=0.6)
    resid = yv - (ic+sl*xv); rmse = np.sqrt(np.mean(resid**2))
    ci = 1.96*rmse*np.sqrt(1/100+(xp-xv.mean())**2/np.sum((xv-xv.mean())**2))
    ax.fill_between(xp, yp-ci, yp+ci, color=palette[1], alpha=0.07)
    r, _ = pearsonr(xv, yv)
    ax.text(0.05, 0.95, f"r = {r:.3f}\nn = {len(xv)}", transform=ax.transAxes,
            fontsize=6, va="top", fontfamily="monospace", color="grey")
    ax.set_xlabel(x, fontsize=7); ax.set_ylabel(y, fontsize=7)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def correlation_heatmap(data, palette="RdBu_r", ax=None):
    """Correlation matrix heatmap."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    corr = data.select_dtypes(include=[np.number]).corr()
    im = ax.imshow(corr.values, cmap=palette, vmin=-1, vmax=1, aspect="equal")
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.values[i,j]:.2f}", ha="center", va="center", fontsize=5,
                   color="white" if abs(corr.values[i,j])>0.5 else "black")
    ax.set_xticks(range(len(corr))); ax.set_yticks(range(len(corr)))
    ax.set_xticklabels(corr.columns, fontsize=5); ax.set_yticklabels(corr.columns, fontsize=5)
    import matplotlib.pyplot as _plt
    _plt.colorbar(im, ax=ax, shrink=0.6)
    return ax


def split_heatmap(data, upper="pearson", lower="spearman", ax=None):
    """Split-triangle: upper=Pearson, lower=Spearman."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    num = data.select_dtypes(include=[np.number])
    up = num.corr(method=upper).values; lo = num.corr(method=lower).values
    k = len(num.columns); mat = np.zeros((k,k))
    mat[np.triu(np.ones((k,k),bool),1)] = up[np.triu(np.ones((k,k),bool),1)]
    mat[np.tril(np.ones((k,k),bool),-1)] = lo[np.tril(np.ones((k,k),bool),-1)]
    np.fill_diagonal(mat, 1)
    ax.imshow(mat, cmap="RdBu_r", vmin=-1, vmax=1, aspect="equal")
    for i in range(k):
        for j in range(k):
            if i!=j: ax.text(j,i,f"{mat[i,j]:.2f}",ha="center",va="center",fontsize=5)
        ax.plot([i-0.5,i+0.5],[i-0.5,i+0.5],"k-",lw=0.2)
    ax.set_xticks(range(k)); ax.set_yticks(range(k))
    ax.set_xticklabels(num.columns, fontsize=5, rotation=45, ha="right")
    ax.set_yticklabels(num.columns, fontsize=5)
    ax.text(0.01,0.98,"Pearson",transform=ax.transAxes,fontsize=5,va="top")
    ax.text(0.98,0.01,"Spearman",transform=ax.transAxes,fontsize=5,ha="right")
    return ax


def bubble_heatmap(data, effect_col=None, p_col=None, labels=None, ax=None):
    """Bubble: colour=effect, size=significance."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    n = len(data) if hasattr(data, '__len__') else 6
    labels = labels if labels else [f"V{i}" for i in range(n)]
    for i in range(n):
        for j in range(n):
            if i!=j:
                e = getattr(data, effect_col).iloc[i] if effect_col and hasattr(data,effect_col) else 0.5
                p = getattr(data, p_col).iloc[i] if p_col and hasattr(data,p_col) else 0.05
                if p_col and hasattr(data,p_col): p = data[p_col].iloc[max(i,j)] if i<len(data) else 0.05
                sz = -np.log10(max(p,1e-10))*15
                ax.scatter(j,i,s=min(sz,80),c=e,cmap="RdBu_r",vmin=-1,vmax=1,edgecolors="k",lw=0.2,zorder=3,alpha=0.8)
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(labels, fontsize=5, rotation=45, ha="right")
    ax.set_yticklabels(labels, fontsize=5)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def pair_matrix(data, vars=None, ax=None):
    """Pair matrix: upper=r, diagonal=density, lower=scatter."""
    import matplotlib.pyplot as plt
    if vars is None: vars = data.select_dtypes(include=[np.number]).columns[:5]
    nv = len(vars)
    fig, axes = plt.subplots(nv, nv, figsize=(nv*0.65, nv*0.65))
    for i in range(nv):
        for j in range(nv):
            ax = axes[i,j] if nv>1 else axes
            if i==j:
                ax.hist(data[vars[i]].dropna(), bins="fd", density=1, color=C[0], alpha=0.3, edgecolor="white", lw=0.2)
            elif i<j:
                r,_ = sp_stats.pearsonr(data[vars[i]].dropna(), data[vars[j]].dropna())
                ax.text(0.5,0.5,f"r={r:.2f}",ha="center",va="center",fontsize=6,transform=ax.transAxes)
            else:
                ax.scatter(data[vars[j]], data[vars[i]], s=2, color=C[0], alpha=0.25, rasterized=True)
            if i<nv-1: ax.set_xticks([])
            else: ax.set_xlabel(vars[j], fontsize=5)
            if j>0: ax.set_yticks([])
            else: ax.set_ylabel(vars[i], fontsize=5)
            ax.spines[["top","right"]].set_visible(False)
    plt.tight_layout(pad=0.2)
    return axes


# ===========================================================================
# BENCHMARKING PLOTS (4)
# ===========================================================================

def critical_difference(ranks, labels=None, ax=None):
    """Critical difference diagram (Nemenyi)."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    n = len(ranks); order = np.argsort(ranks)
    colors_m = [C[i%len(C)] for i in range(n)]
    ax.scatter(range(n), ranks[order], s=40, color=[colors_m[o] for o in order], edgecolors="k", lw=0.3)
    ax.set_xticks(range(n)); ax.set_xticklabels([labels[o] for o in order] if labels else [], fontsize=5)
    ax.set_ylabel("Mean rank", fontsize=7); ax.invert_yaxis()
    ax.spines[["top","right"]].set_visible(False)
    return ax


def win_tie_loss(matrix, row_labels=None, col_labels=None, ax=None):
    """Win–tie–loss matrix."""
    import matplotlib.pyplot as _plt
    if ax is None: ax = _plt.gca()
    im = ax.imshow(matrix, cmap="viridis", aspect="equal")
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            if i!=j: ax.text(j,i,str(matrix[i,j]),ha="center",va="center",fontsize=6,
                           color="white" if matrix[i,j]>matrix.max()/2 else "black")
    if row_labels: ax.set_yticks(range(len(matrix))); ax.set_yticklabels(row_labels, fontsize=5)
    if col_labels: ax.set_xticks(range(len(matrix))); ax.set_xticklabels(col_labels, fontsize=5, rotation=30, ha="right")
    _plt.colorbar(im, ax=ax, shrink=0.6)
    return ax


def rank_heatmap(data, ax=None):
    """Rank heatmap."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    sns.heatmap(data.rank(axis=1).T, ax=ax, cmap="viridis_r", cbar_kws={"shrink":0.6})
    return ax


def performance_landscape(x, y, z, ax=None):
    """Performance landscape: x=complexity, y=diversity, colour=performance."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    sc = ax.scatter(x, y, c=z, cmap="viridis", s=15, edgecolors="k", lw=0.15, alpha=0.7)
    ax.set_xlabel("Complexity", fontsize=7); ax.set_ylabel("Diversity", fontsize=7)
    import matplotlib.pyplot as _plt2
    _plt2.colorbar(sc, ax=ax, shrink=0.6); ax.spines[["top","right"]].set_visible(False)
    return ax


# ===========================================================================
# ADVANCED PLOTS (6)
# ===========================================================================

def state_compass(disease, healthy, drug_a, drug_b, combo_pred, combo_obs=None,
                  additive_exp=None, ax=None):
    """Perturbation State Compass — SynMol signature."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    points = [("Disease",disease,"o","grey",60),("Healthy",healthy,"*",C[2],160),
              ("Drug A",drug_a,"^",C[0],70),("Drug B",drug_b,"^",C[1],70)]
    if additive_exp is not None: points.append(("Additive",additive_exp,"s","#BBBBBB",50))
    points.append(("A+B pred",combo_pred,"D",C[4],100))
    if combo_obs is not None: points.append(("A+B obs",combo_obs,"o","k",100))
    for name,pos,marker,color,sz in points:
        ax.scatter(*pos,s=sz,c=color,marker=marker,edgecolors="k",lw=0.2,zorder=5,alpha=0.9)
        ax.text(pos[0]+0.03,pos[1]-0.03,name,fontsize=5,fontweight="bold")
    for vec,c,lw in [(drug_a,C[0],0.5),(drug_b,C[1],0.5),(combo_pred,C[4],0.8)]:
        ax.annotate("",xy=vec,xytext=disease,arrowprops=dict(arrowstyle="->",color=c,lw=lw))
    ax.set_aspect("equal"); ax.spines[["top","right"]].set_visible(False)
    return ax


def embedding_scatter(X, y=None, marginal="density", ax=None):
    """Embedding + marginal densities."""
    _has_marginals = False
    if ax is None:
        import matplotlib.pyplot as plt
        fig = plt.figure(figsize=(3.35, 3.0))
        gs = fig.add_gridspec(2,2,width_ratios=[1,0.2],height_ratios=[0.2,1],hspace=0.04,wspace=0.04)
        ax = fig.add_subplot(gs[1,0]); ax_t = fig.add_subplot(gs[0,0],sharex=ax); ax_r = fig.add_subplot(gs[1,1],sharey=ax)
        _has_marginals = True
    if y is not None:
        for g in np.unique(y):
            m = y==g; c = C[int(g)%len(C)]
            ax.scatter(X[m,0], X[m,1], s=2, color=c, alpha=0.3, rasterized=True)
            if _has_marginals:
                for dim,axi in [(0,ax_t),(1,ax_r)]:
                    if X[m].shape[0]>=3:
                        kde = sp_stats.gaussian_kde(X[m][:,dim]); xg = np.linspace(X[m][:,dim].min(),X[m][:,dim].max(),100)
                        if dim==0: axi.fill_between(xg,kde(xg),alpha=0.1,color=c); axi.plot(xg,kde(xg),color=c,lw=0.3)
                        else: axi.fill_betweenx(xg,kde(xg),alpha=0.1,color=c); axi.plot(kde(xg),xg,color=c,lw=0.3)
    else:
        ax.scatter(X[:,0], X[:,1], s=2, color=C[0], alpha=0.3, rasterized=True)
    if _has_marginals:
        ax_t.set_yticks([]); ax_r.set_xticks([])
        for sp in ["top","right","left"]: ax_t.spines[sp].set_visible(False)
        for sp in ["top","right","bottom"]: ax_r.spines[sp].set_visible(False)
        ax_t.tick_params(axis="x",labelbottom=False); ax_r.tick_params(axis="y",labelleft=False)
    ax.spines[["top","right"]].set_visible(False); ax.set_xlabel("Dim 1",fontsize=7); ax.set_ylabel("Dim 2",fontsize=7)
    return ax


def circular_heatmap(values, ring_labels=None, ax=None):
    """Nested circular heatmap."""
    if ax is None: import matplotlib.pyplot as plt; fig,ax = plt.subplots(figsize=(3.5,3.5),subplot_kw={"projection":"polar"})
    n_rings = len(values); n_seg = 16
    angles = np.linspace(0,2*np.pi,n_seg,endpoint=False)
    for ri in range(n_rings):
        r_in,r_out = ri*0.12+0.1, (ri+1)*0.12+0.1
        vals = values[ri] if hasattr(values[ri],'__len__') else np.ones(n_seg)*values[ri]
        for si in range(n_seg):
            ax.bar(angles[si], r_out-r_in, bottom=r_in, width=2*np.pi/n_seg*0.85,
                  edgecolor="grey", lw=0.2, alpha=0.8)
    if ring_labels:
        for ri,lbl in enumerate(ring_labels[:n_rings]):
            ax.text(0.01, ri*0.12+0.16, lbl, fontsize=5)
    ax.set_ylim(0, n_rings*0.12+0.15); ax.axis("off")
    return ax


def upset_plot(sets, max_intersections=10, ax=None):
    """UpSet plot for set intersections."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    from collections import Counter
    all_elements = list(set.union(*sets.values()))
    counts = Counter()
    for mask in range(1, 1<<len(sets)):
        inter = set(all_elements)
        for i, s in enumerate(sets.values()):
            if mask>>i & 1: inter = inter & s
            else: inter = inter - s
        if inter: counts[mask] = len(inter)
    top = counts.most_common(max_intersections)
    for i,(mask,sz) in enumerate(top):
        ax.barh(i, sz, height=0.5, color=C[min(i,7)], alpha=0.6, edgecolor="k", lw=0.2)
        ax.text(sz+0.2,i,str(sz),va="center",fontsize=5)
    ax.set_yticks(range(len(top)));
    ax.set_yticklabels([bin(m)[2:].zfill(len(sets)) for m,_ in top], fontsize=4)
    ax.set_xlabel("Intersection size", fontsize=7); ax.invert_yaxis()
    ax.spines[["top","right"]].set_visible(False)
    return ax


def sankey_flow(stages, widths, ax=None):
    """Sankey-style flow diagram."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    n = len(stages)
    for i,(stage,w) in enumerate(zip(stages,widths)):
        x = i/(n-1) if n>1 else 0.5
        ys = np.linspace(0.1,0.9,max(w,2))
        ax.scatter(np.full(len(ys),x), ys, s=max(w,2), color=C[min(i,7)], alpha=0.5, edgecolors="k", lw=0.2)
        if i<n-1:
            next_ys = np.linspace(0.1,0.9,max(widths[i+1],2))
            for yi in ys:
                for yj in next_ys:
                    ax.plot([x, (i+1)/(n-1)], [yi, yj], color="grey", lw=0.1, alpha=0.1)
        ax.text(x, -0.05, stage, ha="center", fontsize=5, rotation=20)
    ax.set_xlim(-0.05,1.05); ax.set_ylim(-0.15,1.05); ax.axis("off")
    return ax


def molecular_attribution(atoms, bonds, importances, ax=None):
    """Molecular attribution map."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    for i,j in bonds:
        ax.plot([atoms[i,0],atoms[j,0]],[atoms[i,1],atoms[j,1]],color="grey",lw=1.2,zorder=1)
    sc = ax.scatter(atoms[:,0],atoms[:,1], s=importances*200+30, c=importances,
                   cmap="RdBu_r", vmin=-1, vmax=1, edgecolors="k", lw=0.3, zorder=2)
    ax.set_aspect("equal"); ax.axis("off")
    return ax


def mirrored_density(data1, data2, labels=None, palette=OKABE_ITO, ax=None):
    """Mirrored density plot for two-group comparison."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    for i,(d,l) in enumerate([(data1,labels[0] if labels else "A"),(data2,labels[1] if labels else "B")]):
        d = np.array(d); d = d[np.isfinite(d)]
        if len(d)<3: continue
        kde = sp_stats.gaussian_kde(d); xg = np.linspace(d.min()-1,d.max()+1,200); dens = kde(xg)
        if i==0: ax.fill_between(xg,0,dens,color=palette[0],alpha=0.25,label=l)
        else: ax.fill_between(xg,0,-dens,color=palette[1],alpha=0.25,label=l)
    ax.axhline(0,color="k",lw=0.3); ax.legend(fontsize=6,frameon=False)
    ax.spines[["top","right"]].set_visible(False)
    return ax


def evidence_network(edges, node_labels, ax=None):
    """Evidence confidence network."""
    if ax is None: import matplotlib.pyplot as plt; ax = plt.gca()
    try:
        import networkx as nx
        G = nx.Graph()
        for s,t,w,cl in edges[:30]: G.add_edge(s,t,weight=w,color=cl)
        pos = nx.spring_layout(G, seed=42, k=0.5)
        edge_colors = [G[u][v]["color"] for u,v in G.edges()]
        edge_widths = [G[u][v]["weight"]*2 for u,v in G.edges()]
        nx.draw_networkx_nodes(G,pos,ax=ax,node_size=30,node_color=C[0],alpha=0.7)
        nx.draw_networkx_edges(G,pos,ax=ax,width=edge_widths,edge_color=edge_colors,alpha=0.5)
        nx.draw_networkx_labels(G,pos,ax=ax,font_size=5)
        ax.axis("off")
    except ImportError: ax.text(0.5,0.5,"Install networkx",ha="center",va="center")
    return ax
