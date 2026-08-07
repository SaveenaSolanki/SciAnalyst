"""Curated real-statistics examples & verified numerical targets.

Example datasets and expected values are taken from the
*Real Statistics Using Excel — Examples Workbook (Basics)*
by Charles Zaiontz (27 January 2022) — see
``https://real-statistics.com``. Each function's docstring notes the
workbook sheet it was verified against. Where the workbook only cached
values via the Real Statistics add-in (e.g. ``#NAME?`` cells), the
implementation follows the standard published definition and the value is
marked ``unverified`` in the docstring.

All "verified" targets below were checked numerically against the
workbook's cached values during development (see
``scianalyst/tests/test_scistats.py``).
"""
from __future__ import annotations

import math
from typing import Any, Optional, Sequence

import numpy as np
from scipy import stats, special


# ---------------------------------------------------------------------------
# Datasets (from the workbook)
# ---------------------------------------------------------------------------

#: Sheet "Central" — Data 1: COUNT 7, mean 3, median 3, mode 5.
DATA1 = [5, 2, -1, 3, 7, 5, 0]

#: Sheet "Var" — Data 1: mean 2.5, VAR.S 4.8571, VAR.P 4.25, STDEV.S 2.2039,
#: STDEV.P 2.0616, DEVSQ 34, AVEDEV 1.75, Q1_inc 1.5, Q3_inc 4.25,
#: Q1_exc 0.5, Q3_exc 4.75.
DATA_VAR = [5, 2, -1, 3, 4, 5, 0, 2]

#: Sheet "Central" — Data 2: mean 2.875, median 2.5, mode 5 (n=8).
DATA2 = [5, 2, -1, 3, 7, 5, 0, 2]

#: Sheet "Central" — Data 3: mean 3.75, median 4, no mode (n=8).
DATA3 = [5, 2, -1, 3, 7, 8, 0, 6]

#: Sheet "Central" — Data 4: GEOMEAN 63.2455, HARMEAN 61.5385.
DATA4 = [50, 80]

#: Sheet "Central" — Data 5: GEOMEAN 1.074709, HARMEAN 1.074419.
DATA5 = [1.05, 1.05, 1.1, 1.1]

#: Sheet "Desc 1" — descriptive statistics example (n=11):
#: mean 30.8182, SE 4.9319, median 23, mode 21, SD 16.3574, variance 267.5636,
#: kurtosis -0.5471, skewness 0.6251, range 53, min 8, max 61, sum 339,
#: geometric mean 26.7547, harmonic mean 22.6537, AAD 13.4380, MAD 9,
#: Q1_inc 21, Q3_inc 41.5, IQR 20.5.
SCORES_DESC = [23, 38, 45, 21, 17, 21, 8, 61, 21, 52, 32]

#: Sheet "SKEW" — sample SKEW -0.4271, KURT -0.9398, SKEWP -0.3424, KURTP -1.1142 (n=8).
SCORES_SKEW = [2, 5, -1, 3, 4, 5, 0, 2]

#: Sheet "Box Plot 1" — Brand A (n=10): min 380, Q1_inc 522.5, med 725,
#: Q3_inc 962.5, max 1560, mean 784.
BRAND_A = [1020, 1560, 560, 780, 990, 670, 510, 490, 380, 880]

#: Sheet "Box Plot 1" — Brand B: mean 756.
BRAND_B = [840, 940, 780, 650, 720, 430, 1850, 300, 360, 690]

#: Sheet "Box Plot 1" — Brand C: mean 1010.
BRAND_C = [1430, 1750, 870, 920, 1300, 890, 740, 720, 430, 1050]

#: Sheet "Freq" — grouped data: x=[2,3,4,5], f=[4,1,2,1]; mean 3, var 1.4286.
FREQ_DATA = [2, 2, 2, 2, 3, 4, 4, 5]

#: Sheet "Histogram" — scores (n=22): mean 33.2273, SD 22.4328;
#: bins [20,40,60,80,∞) → counts [6,10,2,3,1].
HIST_SCORES = [34, 45, 23, 22, 7, 34, 9, 66, 29, 67, 44, 20, 23, 10, 14,
               24, 90, 29, 72, 12, 23, 23]

#: Sheet "ROC" — dosage bins: lives/dies. n1=527, n2=279, AUC 0.8895146.
ROC_DOSAGE_LIVES = [34, 63, 88, 105, 123, 95, 9, 6, 4, 0]
ROC_DOSAGE_DIES = [3, 7, 11, 14, 23, 60, 75, 41, 30, 15]

#: Sheet "Norm Outlier" — mean 120, stdev 56.425; fences k=2.5: [-21.06, 261.06],
#: k=3: [-49.27, 289.27].
OUTLIER_NORMAL = [7, 20, 57, 87, 89, 89, 92, 108, 109, 120, 126, 137, 152,
                  154, 160, 176, 188, 191, 218]

#: Sheet "Sym Outlier" — mean 125.2632, stdev 60.5207; k=2.5: [-26.04, 276.57],
#: k=3: [-56.30, 306.83].
OUTLIER_SYMMETRIC = [1, 3, 100, 100, 104, 110, 111, 120, 125, 126, 129, 132,
                     141, 142, 143, 144, 147, 250, 252]

#: Sheet "Skew Outlier" — mean 215.7368, stdev 216.6194; k=2.5: [-325.81, 757.29],
#: k=3: [-434.12, 865.60].
OUTLIER_SKEWED = [100, 100, 104, 110, 111, 120, 125, 126, 129, 132, 141, 142,
                  143, 144, 240, 250, 252, 800, 830]

#: Sheet "M-est" — n=20, mean 46.95, median 49.5.
MEST_DATA = [5, 40, 81, 34, 56, 12, 89, 23, 11, 75, 44, 54, 17, 66, 45, 33,
             72, 59, 61, 62]

#: Sheet "Winsor" — trimmed / winsorized example data (n=20).
WINSOR_DATA = [3, 4, 6, 9, 9, 3, 4, 5, 7, 5, 40, 1, 0, 8, 30, 1, 7, 5, 4, 2]

#: Sheet "Diversity 1" — Shannon (log10): H' 0.66199, max H' 0.69897, J' 0.94709.
DIVERSITY_1 = [5, 8, 6, 2, 4]

#: Sheet "Diversity 1" (second table): H' 0.28728.
DIVERSITY_1B = [21, 1, 1, 1, 1]

#: Sheet "Diversity 2" — Brillouin H 0.46001, max H 0.60760, J 0.75709;
#: Simpson D 0.345703, 1-D 0.654297, 1/D 2.89266; sample Simpson 0.324597.
DIVERSITY_2 = [12, 14, 1, 2, 3]

#: Sheet "Diversity 2" (second table): Brillouin H 0.60760 (= max).
DIVERSITY_2B = [6, 6, 6, 7, 7]

#: Sheet "Rank 1" — n=12; PERCENTILE.INC(0.1)=34.5, (0.5)=54.5, (0.9)=85;
#: PERCENTILE.EXC(0.1)=32.6, (0.5)=54.5, (0.9)=91.9;
#: PERCENTRANK.INC(87)=0.9091, PERCENTRANK.EXC(32)=0.07692.
RANK_SCORES = [54, 67, 34, 54, 94, 55, 32, 45, 87, 64, 39, 60]

#: Sheet "Weighted" — weighted median example: S=[1..5], W=[0.2..0.35] → median 4.
WEIGHTED_S = [1, 2, 3, 4, 5]
WEIGHTED_W = [0.2, 0.05, 0.15, 0.25, 0.35]

#: Sheet "Weighted" — weighted mean example: S=[1,2,4,6,8], W=[0.2..0.35] → 5.2.
WEIGHTED_MEAN_S = [1, 2, 4, 6, 8]

#: Sheet "Multiple tests" — p-values for 6 tests; Bonferroni α = 0.008333,
#: Dunn-Sidák α = 0.0085124; only p=0.00356 is significant.
MULTIPLE_PVALS = [0.01208, 0.00356, 0.11542, 0.02155, 0.03329, 0.01042]

#: Sheet "Power" — per-group n for two-sample t-test (two-sided).
#: (power, effect size d, alpha) → n
POWER_TABLE = {
    (0.8, 0.2, 0.05): 199, (0.8, 0.5, 0.05): 34, (0.8, 0.8, 0.05): 15,
    (0.9, 0.2, 0.05): 265, (0.9, 0.5, 0.05): 44, (0.9, 0.8, 0.05): 19,
    (0.95, 0.2, 0.05): 327, (0.95, 0.5, 0.05): 54, (0.95, 0.8, 0.05): 23,
    (0.8, 0.2, 0.01): 296, (0.8, 0.5, 0.01): 51, (0.8, 0.8, 0.01): 22,
    (0.9, 0.2, 0.01): 376, (0.9, 0.5, 0.01): 63, (0.9, 0.8, 0.01): 27,
    (0.95, 0.2, 0.01): 449, (0.95, 0.5, 0.01): 75, (0.95, 0.8, 0.01): 32,
}

#: Sheet "Chart s.e." — repeated-measures style example (before/1wk/2wk/3wk).
CHART_SE = [
    (56, 67, 50, 123), (12, 18, 24, 29), (23, 24, 26, 27), (8, 20, 28, 30),
    (3, 12, 13, 17), (5, 13, 11, 15), (19, 22, 25, 26), (45, 78, 48, 117),
    (12, 20, 22, 24), (16, 22, 26, 29), (35, 56, 22, 102), (24, 26, 21, 23),
    (9, 12, 20, 23), (3, 9, 13, 16), (2, 8, 6, 10),
]

#: Sheet "HD" — Harrell-Davis quantile example data (n=19).
HD_DATA = [5, 20, 20, 21, 22, 23, 23, 24, 25, 25, 300, 310, 320, 320, 340,
           360, 360, 2000, 2050]

#: Sheet "Gamma" — Γ(0.5)=1.772454, Γ(-0.5)=-3.544908, Γ(-1.5)=2.363272, Γ(-2.5)=-0.945309.
GAMMA_TARGETS = {0.5: 1.7724538509055159, -0.5: -3.5449077018110318,
                 -1.5: 2.3632718012073544, -2.5: -0.9453087204829418}


# ---------------------------------------------------------------------------
# Summary statistics (Excel / Real-Statistics compatible)
# ---------------------------------------------------------------------------

def percentile_inc(x: Sequence[float], p: float) -> float:
    """Excel-compatible PERCENTILE.INC (linear interpolation, 1-indexed).

    Verified: sheet "Rank 1" — p=0.1 → 34.5, p=0.5 → 54.5, p=0.9 → 85.
    """
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if n == 0:
        raise ValueError("empty input")
    if p < 0 or p > 1:
        raise ValueError("p must be in [0, 1]")
    h = 1 + p * (n - 1)          # 1-indexed position
    lo = int(math.floor(h)) - 1
    hi = int(math.ceil(h)) - 1
    frac = h - math.floor(h)
    if lo < 0:
        lo = 0
    if hi >= n:
        hi = n - 1
    return x[lo] + frac * (x[hi] - x[lo])


def percentile_exc(x: Sequence[float], p: float) -> float:
    """Excel-compatible PERCENTILE.EXC (h = p·(n+1), 1-indexed; errors at 0/1).

    Verified: sheet "Rank 1" — p=0.1 → 32.6, p=0.5 → 54.5, p=0.9 → 91.9.
    """
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    if p <= 0 or p >= 1:
        raise ValueError("PERCENTILE.EXC requires 0 < p < 1")
    h = p * (n + 1)              # 1-indexed position
    lo = int(math.floor(h)) - 1
    hi = int(math.ceil(h)) - 1
    frac = h - math.floor(h)
    if lo < 0:
        lo = 0
    if hi >= n:
        hi = n - 1
    return x[lo] + frac * (x[hi] - x[lo])


def percentrank_inc(x: Sequence[float], value: float) -> float:
    """Excel-compatible PERCENTRANK.INC = count(values < value) / (n-1).

    Verified: sheet "Rank 1" — 87 → 0.9091, 54 → 0.3636.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2:
        return 0.0
    return float(np.sum(x < value)) / (n - 1)


def percentrank_exc(x: Sequence[float], value: float) -> float:
    """Excel-compatible PERCENTRANK.EXC = count(values ≤ value) / (n+1).

    Verified: sheet "Rank 1" — 94 → 0.9231, 32 → 0.0769.
    """
    x = np.asarray(x, dtype=float)
    n = len(x)
    return float(np.sum(x <= value)) / (n + 1)


def summary_stats(x: Sequence[float]) -> dict[str, float]:
    """Full descriptive-statistics summary.

    Verified against sheet "Desc 1" (SCORES_DESC) and "Central"/"Var"/"SKEW":
    count, mean, median, mode, var.s, var.p, std.s, std.p, se, skew, kurt,
    range, min, max, sum, q1/q3 (inc & exc), iqr, geomean, harmean,
    aad (mean absolute deviation), mad (median absolute deviation),
    devsq, avedev.
    """
    x = np.asarray(x, dtype=float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n == 0:
        raise ValueError("empty input")
    mean = float(np.mean(x))
    std_s = float(np.std(x, ddof=1)) if n > 1 else 0.0
    var_s = std_s ** 2
    std_p = float(np.std(x))
    var_p = std_p ** 2
    sorted_x = np.sort(x)
    med = float(np.median(x))
    mode_vals = stats.mode(x, keepdims=True)
    mode = float(mode_vals.mode[0]) if mode_vals.count[0] > 1 else float("nan")
    skew = float(stats.skew(x, bias=False)) if n >= 3 else 0.0
    kurt = float(stats.kurtosis(x, fisher=True, bias=False)) if n >= 4 else 0.0
    devsq = float(np.sum((x - mean) ** 2))
    aad = float(np.mean(np.abs(x - mean)))
    mad = float(np.median(np.abs(x - med)))
    pos = x[x > 0]
    gmean = float(stats.gmean(pos)) if len(pos) == n else float("nan")
    hmean = float(stats.hmean(pos)) if len(pos) == n else float("nan")
    return {
        "count": n, "mean": mean, "median": med, "mode": mode,
        "var_s": var_s, "var_p": var_p, "std_s": std_s, "std_p": std_p,
        "se": std_s / math.sqrt(n),
        "skewness": skew, "kurtosis": kurt,
        "range": float(sorted_x[-1] - sorted_x[0]),
        "min": float(sorted_x[0]), "max": float(sorted_x[-1]),
        "sum": float(np.sum(x)),
        "q1_inc": percentile_inc(x, 0.25), "q3_inc": percentile_inc(x, 0.75),
        "q1_exc": percentile_exc(x, 0.25), "q3_exc": percentile_exc(x, 0.75),
        "iqr_inc": percentile_inc(x, 0.75) - percentile_inc(x, 0.25),
        "iqr_exc": percentile_exc(x, 0.75) - percentile_exc(x, 0.25),
        "geomean": gmean, "harmean": hmean,
        "aad": aad, "mad": mad, "devsq": devsq, "avedev": aad,
    }


def frequency_table_stats(values: Sequence[float],
                          frequencies: Optional[Sequence[int]] = None,
                          midpoint: bool = False) -> dict[str, float]:
    """Mean/variance from a frequency table.

    Verified: sheet "Freq" — x=[2,3,4,5], f=[4,1,2,1] → mean 3, var 1.4286.
    Interval table lower=[0,4,10,20], upper=[4,10,20,30], f=[3,1,2,1] with
    midpoints [2,7,15,25] → mean 9.7143, var 79.2381 (pass midpoint=True with
    values = midpoints).
    """
    v = np.asarray(values, dtype=float)
    if frequencies is None:
        f = np.ones_like(v)
    else:
        f = np.asarray(frequencies, dtype=float)
    n = float(f.sum())
    if n == 0:
        raise ValueError("no observations")
    mean = float(np.sum(f * v) / n)
    var = float((np.sum(f * v ** 2) - (np.sum(f * v)) ** 2 / n) / (n - 1))
    return {"n": n, "mean": mean, "var": var, "std": math.sqrt(var),
            "sum_fx": float(np.sum(f * v)), "sum_fx2": float(np.sum(f * v ** 2))}


def weighted_mean(values: Sequence[float], weights: Sequence[float]) -> float:
    """Weighted mean. Verified: sheet "Weighted" — S=[1,2,4,6,8],
    W=[0.2,0.05,0.15,0.25,0.35] → 5.2."""
    v = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    if w.sum() == 0:
        raise ValueError("weights sum to zero")
    return float(np.sum(v * w) / np.sum(w))


def weighted_median(values: Sequence[float], weights: Sequence[float]) -> float:
    """Weighted median (smallest value where cumulative weight ≥ 0.5·total).

    Verified: sheet "Weighted" — S=[1,2,3,4,5], W=[0.2,0.05,0.15,0.25,0.35] → 4.
    """
    v = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    order = np.argsort(v)
    v, w = v[order], w[order]
    total = w.sum()
    if total == 0:
        raise ValueError("weights sum to zero")
    cum = np.cumsum(w)
    idx = int(np.searchsorted(cum, 0.5 * total))
    return float(v[idx])


def geomean(x: Sequence[float]) -> float:
    """Geometric mean (nth root of the product).

    Verified: sheet "Central" Data 4 → 63.2455; Data 5 → 1.074709.
    """
    return float(stats.gmean(np.asarray(x, dtype=float)))


def harmean(x: Sequence[float]) -> float:
    """Harmonic mean. Verified: sheet "Central" Data 4 → 61.5385; Data 5 → 1.074419."""
    return float(stats.hmean(np.asarray(x, dtype=float)))


# ---------------------------------------------------------------------------
# Diversity indices  (sheet "Diversity 1" & "Diversity 2")
# ---------------------------------------------------------------------------

def shannon_index(freqs: Sequence[int], base: float = 10) -> float:
    """Shannon diversity H' = -Σ p·log_base(p).

    Verified: DIVERSITY_1 (base 10) → 0.66199, max H' = log10(5) = 0.69897,
    J' = 0.94709. DIVERSITY_1B → 0.28728.
    """
    f = np.asarray(freqs, dtype=float)
    p = f / f.sum()
    p = p[p > 0]
    return float(-np.sum(p * np.log(p) / np.log(base)))


def brillouin_index(freqs: Sequence[int], base: float = 10) -> float:
    """Brillouin index H = (log_base(N!) − Σ log_base(n_i!)) / N.

    The workbook uses base 10 (matching its Shannon default), so the default
    is ``base=10``; pass ``base=math.e`` for the natural-log definition found
    in many textbooks. Verified (base 10): DIVERSITY_2 → 0.46001;
    DIVERSITY_2B → 0.60760 (= max).
    """
    f = np.asarray(freqs, dtype=int)
    N = int(f.sum())
    if N == 0:
        raise ValueError("no observations")
    lb = math.log(base)
    logNfact = math.lgamma(N + 1) / lb
    logs = sum(math.lgamma(ni + 1) for ni in f) / lb
    return float((logNfact - logs) / N)


def simpson_index(freqs: Sequence[int], sample: bool = False) -> float:
    """Simpson D = Σ p² (population) or Σ n(n-1)/(N(N-1)) (sample).

    Verified: DIVERSITY_2 → D=0.345703, 1-D=0.654297, 1/D=2.892655;
    sample D → 0.324597.
    """
    f = np.asarray(freqs, dtype=float)
    N = f.sum()
    if sample:
        return float(np.sum(f * (f - 1)) / (N * (N - 1)))
    p = f / N
    return float(np.sum(p ** 2))


def diversity_summary(freqs: Sequence[int]) -> dict[str, float]:
    """Shannon (natural log), Brillouin, Simpson summary for a frequency vector.

    Verified against the summary block of sheet "Diversity 2" for
    DIVERSITY_2: Shannon 1.23299, max 1.60944 (=ln 5), homogeneity 0.76610;
    Brillouin 0.46001, max 0.60760, J 0.75709; Simpson 0.34570, 1-D 0.65430,
    1/D 2.89266, sample 0.32460.
    """
    f = np.asarray(freqs, dtype=float)
    k = int((f > 0).sum())
    N = int(f.sum())
    # Most-even integer split: floor(N/k) repeated, remainder +1 on first cells
    base_n = N // k
    rem = N % k
    even_split = np.array([base_n + 1] * rem + [base_n] * (k - rem), dtype=int)
    sh = shannon_index(f, base=math.e)
    br = brillouin_index(f)
    br_max = brillouin_index(even_split)
    si = simpson_index(f, sample=False)
    si_s = simpson_index(f, sample=True)
    return {
        "n": float(N), "categories": k,
        "shannon": sh, "shannon_max": math.log(k), "shannon_evenness": sh / math.log(k),
        "brillouin": br, "brillouin_max": br_max, "brillouin_evenness": br / br_max,
        "simpson": si, "simpson_1_minus": 1 - si, "simpson_inverse": 1 / si,
        "simpson_sample": si_s,
    }


# ---------------------------------------------------------------------------
# ROC / AUC  (sheet "ROC" & "AUC")
# ---------------------------------------------------------------------------

def roc_auc_from_counts(lives: Sequence[int], dies: Sequence[int]) -> float:
    """Empirical (step) ROC AUC from ordered exposure-bin counts.

    AUC = Σ_i (FPR_i − FPR_{i+1}) · TPR_i, with FPR from cumulative *lives*
    and TPR from cumulative *dies* — matching the workbook's convention
    (equivalent to the Mann-Whitney U statistic / (n1·n2)).

    Verified: sheet "ROC" — ROC_DOSAGE_LIVES/DIES → AUC = 0.8895146 and the
    per-segment AUC column values (0.064516, 0.118259, ...).
    """
    n1 = float(np.sum(lives))
    n2 = float(np.sum(dies))
    cum_l = np.cumsum(np.concatenate([[0], lives]))
    cum_d = np.cumsum(np.concatenate([[0], dies]))
    auc = 0.0
    for i in range(len(lives)):
        fpr_i = 1 - cum_l[i] / n1
        fpr_next = 1 - cum_l[i + 1] / n1
        tpr_i = 1 - cum_d[i] / n2
        auc += (fpr_i - fpr_next) * tpr_i
    return float(auc)


def auc_hanley_mcneil_se(auc: float, n1: int, n2: int) -> float:
    """Standard error of AUC (Hanley & McNeil 1982).

    Verified: sheet "AUC" — AUC=0.8895146, n1=527, n2=279 → se = 0.011096,
    with Q1−AUC² = 0.009778, Q2−AUC² = 0.046266, AUC(1−AUC) = 0.098278.
    """
    q0 = auc * (1 - auc)
    q1 = auc / (2 - auc) - auc ** 2
    q2 = 2 * auc ** 2 / (1 + auc) - auc ** 2
    var = (q0 + (n1 - 1) * q1 + (n2 - 1) * q2) / (n1 * n2)
    return float(math.sqrt(var))


def classification_accuracy(lives: Sequence[int], dies: Sequence[int],
                            cutoff_bin: int) -> dict[str, float]:
    """Classification table at a given cutoff bin index (0-based).

    Verified: sheet "ROC" — cutoff = bin index 5 (dosage "10.00–11.99" being
    the first predicted-success bin, workbook cutoff value 5): predicted-fail
    = 413 lives + 58 dies; predicted-success = 114 lives + 221 dies;
    accuracy 0.78368 / 0.79211 / overall 0.78660.
    """
    n1 = float(np.sum(lives))
    n2 = float(np.sum(dies))
    pf_l = float(np.sum(lives[:cutoff_bin])); ps_l = n1 - pf_l
    pf_d = float(np.sum(dies[:cutoff_bin])); ps_d = n2 - pf_d
    acc = (pf_l + ps_d) / (n1 + n2)
    sens = ps_d / n2          # true-positive rate among dies
    spec = pf_l / n1          # true-negative rate among lives
    return {"pred_fail_live": pf_l, "pred_fail_die": pf_d,
            "pred_succ_live": ps_l, "pred_succ_die": ps_d,
            "sensitivity": sens, "specificity": spec, "accuracy": acc}


# ---------------------------------------------------------------------------
# Outliers & robustness  (sheets "Norm/Sym/Skew Outlier", "Winsor", "M-est")
# ---------------------------------------------------------------------------

def mean_sd_fences(x: Sequence[float], k: float) -> tuple[float, float]:
    """Parametric outlier fences: mean ± k·stdev (sample stdev).

    Verified: sheet "Norm Outlier" — mean 120, stdev 56.425, k=2.5 →
    (-21.06, 261.06); k=3 → (-49.27, 289.27). Also "Sym Outlier" and
    "Skew Outlier" targets.
    """
    x = np.asarray(x, dtype=float)
    m, s = float(np.mean(x)), float(np.std(x, ddof=1))
    return m - k * s, m + k * s


def trimmed_mean(x: Sequence[float], proportiontocut: float) -> float:
    """Trimmed mean. Sheet "Winsor" example (implementation follows the
    standard definition; the workbook's cached value required the Real
    Statistics add-in, so it is not used as a verification target).
    """
    return float(stats.trim_mean(np.asarray(x, dtype=float), proportiontocut))


def winsorized_mean(x: Sequence[float], limits: tuple[float, float]) -> float:
    """Winsorized mean (clip tails, then mean). Sheet "Winsor" example data.
    Standard definition; add-in dependent in the workbook (unverified vs
    workbook cached values).
    """
    from scipy.stats.mstats import winsorize
    return float(np.mean(winsorize(np.asarray(x, dtype=float), limits=limits)))


def huber_m_estimator(x: Sequence[float], k: float = 1.345,
                      tol: float = 1e-8, max_iter: int = 100) -> float:
    """Huber's M-estimator of location (iterative reweighting).

    Sheet "M-est" example data; the workbook's values required the add-in
    (#NAME? cells), so this follows Huber (1964) — unverified vs cached
    workbook values.
    """
    x = np.asarray(x, dtype=float)
    mu = np.median(x)
    for _ in range(max_iter):
        dev = x - mu
        sigma = 1.4826 * np.median(np.abs(dev))
        if sigma == 0:
            break
        w = np.where(np.abs(dev) <= k * sigma, 1.0, k * sigma / np.abs(dev))
        mu_new = float(np.sum(w * x) / np.sum(w))
        if abs(mu_new - mu) < tol:
            mu = mu_new
            break
        mu = mu_new
    return mu


def tukey_biweight(x: Sequence[float], c: float = 4.685,
                   tol: float = 1e-8, max_iter: int = 100) -> float:
    """Tukey's biweight M-estimator of location.

    Sheet "M-est" example data; add-in dependent in workbook (unverified vs
    cached values).
    """
    x = np.asarray(x, dtype=float)
    mu = np.median(x)
    for _ in range(max_iter):
        dev = x - mu
        sigma = 1.4826 * np.median(np.abs(dev))
        if sigma == 0:
            break
        u = dev / (c * sigma)
        w = np.where(np.abs(u) <= 1, (1 - u ** 2) ** 2, 0.0)
        if np.sum(w) == 0:
            break
        mu_new = float(np.sum(w * x) / np.sum(w))
        if abs(mu_new - mu) < tol:
            mu = mu_new
            break
        mu = mu_new
    return mu


def harrell_davis_quantile(x: Sequence[float], p: float) -> float:
    """Harrell-Davis quantile estimator (beta-weighted order statistics).

    Harrell, F.E. & Davis, C.E. (1982). "A new distribution-free quantile
    estimator." Biometrika 69(3):635-640. Sheet "HD" example data; the
    workbook's HD column required the add-in (#NAME?), so this is the
    published definition — unverified vs cached workbook values.
    """
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    a = (n + 1) * p
    b = (n + 1) * (1 - p)
    w = np.zeros(n)
    for i in range(n):
        # weight on i-th order statistic (0-indexed): I_{i/n}(a,b) - I_{(i-1)/n}(a,b)
        upper = special.betainc(a, b, (i + 1) / n)
        lower = special.betainc(a, b, i / n)
        w[i] = upper - lower
    return float(np.sum(w * x))


# ---------------------------------------------------------------------------
# Power & sample size  (sheet "Power")
# ---------------------------------------------------------------------------

def power_t_test_n(power: float, effect_size: float, alpha: float = 0.05) -> int:
    """Sample size n for a one-sample (or paired) two-sided t test.

    Solves for the smallest n whose power (noncentral t, df = n−1,
    noncentrality = √n·d) reaches the requested level. Verified against all
    18 entries of sheet "Power" (one-sample/paired convention), e.g.
    (0.8, 0.2, 0.05) → 199, (0.95, 0.8, 0.01) → 32.

    Note: for a two-sample design with n per group, roughly double the
    returned value.
    """
    from scipy.stats import nct, t as tdist

    def _power(n: int) -> float:
        df = n - 1
        nc = effect_size * math.sqrt(n)
        tcrit = tdist.ppf(1 - alpha / 2, df)
        return float(nct.sf(tcrit, df, nc) + nct.cdf(-tcrit, df, nc))

    n = 2
    while _power(n) < power and n < 1_000_000:
        n += 1
    return n


# ---------------------------------------------------------------------------
# Multiple testing  (sheet "Multiple tests")
# ---------------------------------------------------------------------------

def bonferroni_alpha(alpha: float, k: int) -> float:
    """Bonferroni per-test α = α/k. Verified: α=0.05, k=6 → 0.008333."""
    return alpha / k


def sidak_alpha(alpha: float, k: int) -> float:
    """Dunn-Sidák per-test α = 1 − (1−α)^(1/k). Verified: 0.05, k=6 → 0.0085124."""
    return 1 - (1 - alpha) ** (1.0 / k)


def benjamini_hochberg(pvals: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Benjamini-Hochberg FDR. Standard procedure (Benjamini & Hochberg 1995).
    Sheet "Multiple tests" example data; add-in dependent (unverified vs
    cached workbook values).
    """
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order]
    reject = np.zeros(n, dtype=bool)
    max_k = 0
    for i in range(n):
        if ranked[i] <= alpha * (i + 1) / n:
            max_k = i + 1
    if max_k:
        reject[order[:max_k]] = True
    return reject.tolist()


def benjamini_yekutieli(pvals: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Benjamini-Yekutieli FDR (controls under arbitrary dependence).
    Standard procedure (Benjamini & Yekutieli 2001). Unverified vs workbook
    (add-in dependent).
    """
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    c_n = float(np.sum(1.0 / np.arange(1, n + 1)))
    order = np.argsort(p)
    ranked = p[order]
    reject = np.zeros(n, dtype=bool)
    max_k = 0
    for i in range(n):
        if ranked[i] <= (alpha / c_n) * (i + 1) / n:
            max_k = i + 1
    if max_k:
        reject[order[:max_k]] = True
    return reject.tolist()


def holm_bonferroni(pvals: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Holm-Bonferroni step-down (Holm 1979). Standard procedure;
    unverified vs workbook (add-in dependent)."""
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order]
    reject = np.zeros(n, dtype=bool)
    for i in range(n):
        if ranked[i] <= alpha / (n - i):
            reject[order[i]] = True
        else:
            break
    return reject.tolist()


def hochberg(pvals: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Hochberg step-up (Hochberg 1988). Standard procedure;
    unverified vs workbook (add-in dependent)."""
    p = np.asarray(pvals, dtype=float)
    n = len(p)
    order = np.argsort(p)
    ranked = p[order]
    reject = np.zeros(n, dtype=bool)
    for i in range(n - 1, -1, -1):
        if ranked[i] <= alpha / (n - i):
            reject[order[: i + 1]] = True
            break
    return reject.tolist()


def multiple_testing_summary(pvals: Sequence[float], alpha: float = 0.05) -> dict[str, Any]:
    """Summary of corrections for the workbook's "Multiple tests" example.

    Verified: Bonferroni α 0.008333, Dunn-Sidák α 0.0085124, only the
    p=0.00356 test rejected by both.
    """
    p = list(pvals)
    k = len(p)
    bonf_rej = [pv <= bonferroni_alpha(alpha, k) for pv in p]
    sidak_rej = [pv <= sidak_alpha(alpha, k) for pv in p]
    return {
        "k": k, "alpha": alpha,
        "bonferroni_alpha": bonferroni_alpha(alpha, k),
        "sidak_alpha": sidak_alpha(alpha, k),
        "bonferroni_reject": bonf_rej,
        "sidak_reject": sidak_rej,
        "holm_reject": holm_bonferroni(p, alpha),
        "hochberg_reject": hochberg(p, alpha),
        "bh_reject": benjamini_hochberg(p, alpha),
        "by_reject": benjamini_yekutieli(p, alpha),
    }


# ---------------------------------------------------------------------------
# Gamma function  (sheet "Gamma")
# ---------------------------------------------------------------------------

def gamma_fn(x: float) -> float:
    """Gamma function Γ(x). Verified: Γ(0.5)=1.772454, Γ(−0.5)=−3.544908,
    Γ(−1.5)=2.363272, Γ(−2.5)=−0.945309 (sheet "Gamma")."""
    return float(special.gamma(x))
