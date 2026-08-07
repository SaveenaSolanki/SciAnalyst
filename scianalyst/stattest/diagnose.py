"""Module 5 — Assumption Diagnostic Engine (Mode B, data-aware).

Runs quantitative diagnostics but NEVER uses them as automatic yes/no gates
(§17, §18, §27). Results are reported alongside scientific judgment.
"""
from __future__ import annotations

from typing import Any, Optional, Sequence

import numpy as np


def normality_diagnostics(x: Sequence[float], label: str = "residuals") -> dict[str, Any]:
    """Skewness, kurtosis, Shapiro (small n only), note on interpretation."""
    from scipy import stats
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    out: dict[str, Any] = {
        "n": n, "variable": label,
        "skewness": float(stats.skew(x, bias=False)) if n >= 3 else None,
        "kurtosis_excess": float(stats.kurtosis(x, fisher=True, bias=False)) if n >= 4 else None,
        "min": float(x.min()), "max": float(x.max()),
        "shapiro_p": None,
        "interpretation": "",
    }
    if 3 <= n <= 5000:
        _, p = stats.shapiro(x)
        out["shapiro_p"] = float(p)
    # §17 guardrail note
    if n > 200:
        out["interpretation"] = (f"n={n}: formal normality tests can reject negligible "
                                 "deviations; judge by Q-Q plot and practical skewness.")
    elif n < 10:
        out["interpretation"] = (f"n={n}: low power for normality tests; rely on design "
                                 "and estimand, plus plots.")
    else:
        out["interpretation"] = "Inspect Q-Q plot and skewness; consider residual diagnostics."
    return out


def variance_diagnostics(groups: Sequence[Sequence[float]]) -> dict[str, Any]:
    """Group variance ratios + Levene (diagnostic only, not a gate, §18)."""
    from scipy import stats
    g = [np.asarray(x, float) for x in groups]
    g = [x[~np.isnan(x)] for x in g]
    vars_ = [float(x.var(ddof=1)) for x in g if len(x) > 1]
    ratio = max(vars_) / min(vars_) if len(vars_) > 1 and min(vars_) > 0 else None
    levene_p = None
    if all(len(x) >= 2 for x in g) and len(g) >= 2:
        levene_p = float(stats.levene(*g).pvalue)
    return {
        "group_variances": vars_,
        "max_min_variance_ratio": ratio,
        "levene_p": levene_p,
        "interpretation": ("Variance ratio > 4-10 with unequal n suggests "
                           "heteroscedasticity — Welch-based methods are then preferred."),
    }


def overdispersion_check(means: Sequence[float], variances: Sequence[float]) -> dict[str, Any]:
    """For counts: mean ≈ variance is the Poisson assumption."""
    ratio = [v / m for m, v in zip(means, variances) if m > 0]
    return {
        "variance_mean_ratios": ratio,
        "overdispersed": bool(ratio and max(ratio) > 2),
        "interpretation": ("Ratio ≈ 1 supports Poisson; ratio > 2 suggests "
                           "overdispersion → negative-binomial model."),
    }


def missingness_report(df: Any) -> dict[str, Any]:
    """Per-column missing counts/percentages."""
    import pandas as pd
    if not isinstance(df, pd.DataFrame):
        return {"error": "not a DataFrame"}
    miss = df.isna().sum()
    total = len(df)
    return {
        "total_rows": total,
        "missing_per_column": {str(k): int(v) for k, v in miss.items() if v > 0},
        "overall_percentage": float(miss.sum().sum() / (total * df.shape[1]) * 100)
        if df.shape[1] else 0.0,
    }


def constant_columns(df: Any) -> list[str]:
    import pandas as pd
    if not isinstance(df, pd.DataFrame):
        return []
    return [str(c) for c in df.columns if df[c].nunique(dropna=True) <= 1]


def cell_counts_adequacy(table: Any) -> dict[str, Any]:
    """Expected-count adequacy for a contingency table."""
    from scipy.stats import chi2_contingency
    t = np.asarray(table, dtype=float)
    if t.ndim != 2 or t.size == 0:
        return {"adequate": None, "min_expected": None}
    try:
        _, _, exp, _ = chi2_contingency(t)
    except ValueError:
        return {"adequate": False, "min_expected": 0.0}
    return {"min_expected": float(exp.min()), "adequate": bool(exp.min() >= 5)}
