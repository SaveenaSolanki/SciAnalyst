"""Statistical intelligence — test selection, effect sizes, corrections."""
from __future__ import annotations
import numpy as np, pandas as pd
from scipy.stats import (ttest_ind, ttest_rel, mannwhitneyu, wilcoxon,
                         f_oneway, kruskal, pearsonr, spearmanr, shapiro, levene)
from dataclasses import dataclass
from typing import Literal


@dataclass
class StatRecommendation:
    test_name: str
    test_label: str
    pairing: Literal["independent", "paired", "repeated"]
    assumptions: list[str]
    effect_size: str
    effect_size_label: str
    ci_method: str
    correction: str = "fdr_bh"
    notes: str = ""


def recommend_test(
    df: pd.DataFrame,
    outcome: str,
    grouping: str | None = None,
    pairing_key: str | None = None,
    n_groups: int = 2,
) -> StatRecommendation:
    """Recommend statistical test based on data structure."""
    has_pairing = pairing_key is not None and pairing_key in df.columns
    is_paired_design = has_pairing or (
        grouping and grouping in df.columns and df[grouping].nunique() == 2 and pairing_key
    )

    # Check normality for small samples
    is_normal = True
    if outcome in df.columns:
        vals = df[outcome].dropna()
        if len(vals) >= 3 and len(vals) <= 5000:
            _, p = shapiro(vals)
            is_normal = p > 0.05

    # Categorical outcome → classification metrics
    if outcome in df.columns and df[outcome].dtype in ("object", "bool", "int64") and df[outcome].nunique() <= 5:
        return StatRecommendation(
            test_name="chi2_contingency", test_label="χ² test of independence",
            pairing="independent",
            assumptions=["Expected count ≥5 in each cell", "Random sampling"],
            effect_size="cramers_v", effect_size_label="Cramér's V",
            ci_method="bootstrap", notes="Use Fisher's exact for small expected counts."
        )

    # Two groups
    if n_groups == 2:
        if is_paired_design:
            if is_normal:
                return StatRecommendation(
                    test_name="paired_t_test", test_label="Paired Student's t-test",
                    pairing="paired", assumptions=["Normality of differences", "No extreme outliers"],
                    effect_size="cohens_d", effect_size_label="Cohen's d (paired)",
                    ci_method="parametric", notes="Equivalent to one-sample t-test on differences."
                )
            else:
                return StatRecommendation(
                    test_name="wilcoxon_signed_rank", test_label="Wilcoxon signed-rank test",
                    pairing="paired", assumptions=["Symmetric distribution of differences", "Ordinal or continuous"],
                    effect_size="rank_biserial", effect_size_label="Rank-biserial correlation",
                    ci_method="bootstrap", notes="Cannot reach p<0.05 for n<6."
                )
        else:
            if is_normal:
                return StatRecommendation(
                    test_name="welch_t_test", test_label="Welch's t-test",
                    pairing="independent", assumptions=["Normality", "Independence"],
                    effect_size="cohens_d", effect_size_label="Cohen's d",
                    ci_method="parametric", notes="Does not assume equal variance."
                )
            else:
                return StatRecommendation(
                    test_name="mann_whitney_u", test_label="Mann–Whitney U test",
                    pairing="independent", assumptions=["Independence", "Ordinal or continuous"],
                    effect_size="rank_biserial", effect_size_label="Rank-biserial correlation",
                    ci_method="bootstrap",
                )

    # 3+ groups
    else:
        if is_paired_design:
            return StatRecommendation(
                test_name="friedman_test", test_label="Friedman test",
                pairing="repeated", assumptions=["Matched groups", "Ordinal or continuous"],
                effect_size="kendall_w", effect_size_label="Kendall's W",
                ci_method="bootstrap", correction="fdr_bh",
                notes="Post-hoc: Nemenyi test or pairwise Wilcoxon with FDR."
            )
        else:
            if is_normal:
                return StatRecommendation(
                    test_name="anova_one_way", test_label="One-way ANOVA",
                    pairing="independent", assumptions=["Normality", "Homogeneity of variance", "Independence"],
                    effect_size="eta_squared", effect_size_label="η²",
                    ci_method="bootstrap", correction="fdr_bh",
                    notes="Post-hoc: Tukey HSD. If variance unequal: Welch ANOVA."
                )
            else:
                return StatRecommendation(
                    test_name="kruskal_wallis", test_label="Kruskal–Wallis test",
                    pairing="independent", assumptions=["Independence", "Ordinal or continuous"],
                    effect_size="epsilon_squared", effect_size_label="ε²",
                    ci_method="bootstrap", correction="fdr_bh",
                    notes="Post-hoc: Dunn's test with FDR correction."
                )

    # Default fallback
    return StatRecommendation(
        test_name="mann_whitney_u", test_label="Mann–Whitney U",
        pairing="independent", assumptions=["Independence", "Ordinal or continuous"],
        effect_size="rank_biserial", effect_size_label="Rank-biserial r",
        ci_method="bootstrap",
    )


def cohens_d(g1: np.ndarray, g2: np.ndarray) -> float:
    n1, n2 = len(g1), len(g2)
    sp = np.sqrt(((n1-1)*g1.var(ddof=1)+(n2-1)*g2.var(ddof=1))/(n1+n2-2))
    return (g1.mean()-g2.mean())/sp if sp != 0 else 0


def format_p(p: float) -> str:
    if p < 0.0001: return "p < 0.0001"
    return f"p = {p:.4f}"
