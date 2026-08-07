"""Modules 5-9, 11, 13 — diagnostics, effects, corrections, viz, methods, provenance.

Small deterministic modules that support the decision engine. Effect-size
computations run when data are available (Mode B); recommendations name the
effect measure and CI in Mode A.
"""
from __future__ import annotations

from typing import Any, Optional, Sequence

import numpy as np

# ---------------------------------------------------------------------------
# Module 6 — Effect size engine
# ---------------------------------------------------------------------------

def cohens_d(g1: Sequence[float], g2: Sequence[float], pooled: bool = True) -> float:
    a, b = np.asarray(g1, float), np.asarray(g2, float)
    if pooled:
        sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) /
                     (len(a) + len(b) - 2))
    else:  # Welch-style denominator
        sp = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return float((a.mean() - b.mean()) / sp) if sp else 0.0


def hedges_g(g1: Sequence[float], g2: Sequence[float]) -> float:
    d = cohens_d(g1, g2, pooled=True)
    n1, n2 = len(g1), len(g2)
    df = n1 + n2 - 2
    return float(d * (1 - 3 / (4 * df - 1)))


def cohens_dz(paired_diff: Sequence[float]) -> float:
    x = np.asarray(paired_diff, float)
    return float(x.mean() / x.std(ddof=1)) if x.std(ddof=1) else 0.0


def rank_biserial(g1: Sequence[float], g2: Sequence[float]) -> float:
    """Mann-Whitney rank-biserial r."""
    from scipy.stats import mannwhitneyu
    u, _ = mannwhitneyu(g1, g2, alternative="two-sided")
    n1, n2 = len(g1), len(g2)
    return float(2 * u / (n1 * n2) - 1)


def eta_squared_from_f(f_stat: float, df1: int, df2: int) -> float:
    return float(f_stat * df1 / (f_stat * df1 + df2))


def cramers_v(chi2: float, n: int, min_dim: int) -> float:
    return float(np.sqrt(chi2 / (n * (min_dim - 1))))


def mean_diff_ci(g1: Sequence[float], g2: Sequence[float],
                 conf: float = 0.95) -> tuple[float, float]:
    """Welch CI for the mean difference (two independent groups)."""
    from scipy import stats
    a, b = np.asarray(g1, float), np.asarray(g2, float)
    va, vb = a.var(ddof=1), b.var(ddof=1)
    na, nb = len(a), len(b)
    se = np.sqrt(va / na + vb / nb)
    df = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
    t = stats.t.ppf(1 - (1 - conf) / 2, df)
    md = a.mean() - b.mean()
    return float(md - t * se), float(md + t * se)


def paired_diff_ci(diffs: Sequence[float], conf: float = 0.95) -> tuple[float, float]:
    from scipy import stats
    x = np.asarray(diffs, float)
    se = x.std(ddof=1) / np.sqrt(len(x))
    t = stats.t.ppf(1 - (1 - conf) / 2, len(x) - 1)
    return float(x.mean() - t * se), float(x.mean() + t * se)


def pearson_ci(r: float, n: int, conf: float = 0.95) -> tuple[float, float]:
    """Fisher-z CI for Pearson r."""
    from scipy import stats
    z = np.arctanh(r)
    se = 1 / np.sqrt(n - 3)
    zc = stats.norm.ppf(1 - (1 - conf) / 2)
    lo, hi = np.tanh(z - zc * se), np.tanh(z + zc * se)
    return float(lo), float(hi)


def spearman_ci(rho: float, n: int, conf: float = 0.95) -> tuple[float, float]:
    return pearson_ci(rho, n, conf)


def odds_ratio_ci(a: float, b: float, c: float, d: float,
                  conf: float = 0.95) -> tuple[float, float]:
    """Woolf CI for OR from a 2×2 table [[a,b],[c,d]]."""
    from scipy import stats
    or_ = (a * d) / (b * c) if b * c else np.inf
    se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    z = stats.norm.ppf(1 - (1 - conf) / 2)
    return float(np.exp(np.log(or_) - z * se)), float(np.exp(np.log(or_) + z * se))


def effect_size_label_map() -> dict[str, str]:
    return {
        "mean_difference": "Mean difference",
        "hedges_g": "Hedges' g",
        "cohens_d": "Cohen's d",
        "cohens_dz": "Cohen's dz",
        "rank_biserial": "Rank-biserial r",
        "eta_squared": "η²",
        "omega_squared": "ω²",
        "partial_eta_squared": "Partial η²",
        "pearson_r": "Pearson's r",
        "spearman_rho": "Spearman's ρ",
        "kendall_tau": "Kendall's τ",
        "odds_ratios": "Odds ratio (OR)",
        "risk_ratio": "Risk ratio (RR)",
        "risk_difference": "Risk difference",
        "hazard_ratio": "Hazard ratio (HR)",
        "incidence_rate_ratio": "Incidence rate ratio (IRR)",
        "rate_ratios": "Rate ratio",
        "cramers_v": "Cramér's V",
        "phi": "φ",
        "cohens_kappa": "Cohen's κ",
        "icc": "ICC",
        "standardized_betas": "Standardized β",
        "r_squared": "R²",
        "kendalls_w": "Kendall's W",
        "epsilon_squared": "ε²",
        "proportion_difference": "Proportion difference",
        "mean_bias": "Mean bias (Bland-Altman)",
        "limits_of_agreement": "Limits of agreement",
    }


def describe_effect_size(key: str) -> str:
    return effect_size_label_map().get(key, key)


# ---------------------------------------------------------------------------
# Module 7 — Multiple testing engine
# ---------------------------------------------------------------------------

def correct_pvalues(pvals: Sequence[float], method: str = "benjamini_hochberg",
                    alpha: float = 0.05) -> dict[str, Any]:
    """Returns raw p, adjusted q/p, and the rejection set."""
    from statsmodels.stats.multitest import multipletests
    methods = {
        "benjamini_hochberg": "fdr_bh",
        "bonferroni": "bonferroni",
        "holm": "holm",
        "hochberg": "hochberg",
        "sidak": "sidak",
        "benjamini_yekutieli": "fdr_by",
    }
    sm_method = methods.get(method, "fdr_bh")
    reject, p_adj, _, _ = multipletests(list(pvals), alpha=alpha, method=sm_method)
    return {
        "method": method,
        "raw_p": [float(p) for p in pvals],
        "adjusted_p": [float(p) for p in p_adj],
        "reject": [bool(r) for r in reject],
        "alpha": alpha,
    }


# ---------------------------------------------------------------------------
# Module 8 — Post-hoc engine
# ---------------------------------------------------------------------------

POSTHOC_MAP = {
    "one_way_anova": "tukey_hsd",
    "welch_anova": "games_howell",
    "kruskal_wallis": "dunn",
    "repeated_measures_anova": "paired_contrasts_corrected",
    "friedman": "wilcoxon_paired_corrected",
    "two_way_anova": "emmeans_contrasts",
}

def posthoc_for(test: str) -> Optional[str]:
    return POSTHOC_MAP.get(test)


def posthoc_code(test: str, python: bool = True) -> str:
    from .registry import get_test
    ph = posthoc_for(test)
    if not ph:
        return ""
    if ph == "tukey_hsd":
        return ("from statsmodels.stats.multicomp import pairwise_tukeyhsd\n"
                "pairwise_tukeyhsd(data['y'], data['group'])") if python else \
               "TukeyHSD(aov(y ~ group, data = df))"
    if ph == "games_howell":
        return ("import pingouin as pg\n"
                "pg.pairwise_gameshowell(data, dv='y', between='group')") if python else \
               "rstatix::games_howell_test(df, y ~ group)"
    if ph == "dunn":
        return ("import scikit_posthocs as sp\n"
                "sp.posthoc_dunn(data['y'], data['group'], p_adjust='fdr_bh')") if python else \
               "FSA::dunnTest(y ~ group, data = df, method = 'bh')"
    if ph == "wilcoxon_paired_corrected":
        return ("import pingouin as pg\n"
                "pg.pairwise_tests(data, dv='y', within='time', "
                "padjust='fdr_bh')") if python else \
               "rstatix::wilcox_test(df, y ~ time, paired = TRUE, p.adjust.method = 'BH')"
    if ph == "paired_contrasts_corrected":
        return ("import pingouin as pg\n"
                "pg.pairwise_tests(data, dv='y', within='time', "
                "padjust='fdr_bh')") if python else \
               "emmeans::emmeans(model, pairwise ~ time)"
    if ph == "emmeans_contrasts":
        return ("import pingouin as pg\n"
                "pg.pairwise_tests(data, dv='y', between=['a','b'], "
                "padjust='fdr_bh')") if python else \
               "emmeans::emmeans(model, pairwise ~ a * b)"
    return ""


# ---------------------------------------------------------------------------
# Module 9 — Visualization recommender
# ---------------------------------------------------------------------------

VIZ_MAP = {
    "two_group_continuous": ["boxplot + individual observations (strip/jitter)",
                             "violin + points", "estimation plot (Gardner-Altman)"],
    "two_group_paired_continuous": ["paired dot/line plot (each subject one line)",
                                    "raincloud of paired differences"],
    "multigroup_continuous": ["box/violin + raw data per group", "grouped means ± 95% CI"],
    "two_group_binary": ["proportion plot with CI", "mosaic plot"],
    "two_group_paired_binary": ["paired proportion plot (McNemar arcs)"],
    "categorical_association": ["mosaic plot", "grouped bar with proportions"],
    "association": ["scatter plot + fitted line (with CI band)"],
    "regression": ["coefficient/forest plot", "residual diagnostic panels"],
    "survival": ["Kaplan-Meier curves with number-at-risk table", "forest plot of HRs"],
    "rate_incidence": ["point-range rate plot", "forest of rate ratios"],
    "agreement": ["Bland-Altman plot", "confusion matrix / agreement heatmap"],
    "one_sample": ["histogram + KDE with reference line", "Q-Q plot", "estimation plot"],
    "mixed_model": ["spaghetti plot (individual trajectories)", "predicted means ± CI"],
    "multiple_testing": ["volcano plot (log2FC vs -log10 q)", "FDR/effect-size plot"],
}

def visualize_for(family: str) -> list[str]:
    return VIZ_MAP.get(family, ["descriptive plot appropriate to the data"])


def viz_code(family: str) -> str:
    code = {
        "two_group_continuous": (
            "import matplotlib.pyplot as plt, seaborn as sns\n"
            "sns.boxplot(data=df, x='group', y='y', showfliers=False)\n"
            "sns.stripplot(data=df, x='group', y='y', color='k', alpha=0.5, jitter=True)"),
        "two_group_paired_continuous": (
            "for sub in df['subject'].unique():\n"
            "    sub_df = df[df['subject'] == sub]\n"
            "    plt.plot([0,1], sub_df['y'], color='grey', alpha=0.4)\n"
            "sns.stripplot(data=df, x='time', y='y', jitter=False)"),
        "survival": (
            "from lifelines import KaplanMeierFitter\n"
            "kmf = KaplanMeierFitter()\n"
            "kmf.fit(t, event_observed=e); kmf.plot_survival_function()"),
        "association": "sns.regplot(x=x, y=y, ci=95)",
        "regression": "sns.regplot / forest plot of coefficients with CIs",
        "categorical_association": "sns.histplot(df, x='a', hue='b', stat='proportion', multiple='dodge')",
        "agreement": "bland-altman plot (mean difference vs average, ±1.96 SD lines)",
        "one_sample": "sns.histplot(x) + axvline(reference)",
        "mixed_model": "sns.lineplot(data=df, x='time', y='y', hue='group', units='subject', estimator=None, alpha=0.2)",
    }
    return code.get(family, "sns.displot / descriptive plot")


# ---------------------------------------------------------------------------
# Module 11 — Scientific methods writer
# ---------------------------------------------------------------------------

def methods_sentence_for(rec: Any) -> str:
    """Build a manuscript-ready sentence; fallback to the engine's sentence."""
    if rec.methods_sentence:
        return rec.methods_sentence
    primary = rec.primary_test.replace("_", " ").title()
    return (f"Differences were assessed using {primary}; effect sizes are reported "
            f"with {int(rec.confidence_interval * 100)}% confidence intervals.")


def pvalue_string(p: Optional[float]) -> str:
    """§34 exact p-value reporting."""
    if p is None:
        return "p not available"
    if p < 0.001:
        return "p < 0.001"
    if p == 0:
        return "p < 0.0001"
    return f"p = {p:.3f}".rstrip("0").rstrip(".") if p >= 0.001 else f"p = {p:.3g}"


# ---------------------------------------------------------------------------
# Module 13 — Explanation / provenance
# ---------------------------------------------------------------------------

def explain_recommendation(rec: Any) -> str:
    parts = []
    if rec.why:
        parts.append(rec.why)
    if rec.reasons:
        parts.append("Design elements that drove the choice: " + "; ".join(rec.reasons))
    if rec.posthoc:
        parts.append(f"Post-hoc comparisons: {rec.posthoc}.")
    if rec.multiple_testing:
        parts.append(f"Multiple-testing control: {rec.multiple_testing}.")
    if rec.warnings:
        parts.append("Warnings: " + " ".join(rec.warnings))
    return " ".join(parts)
