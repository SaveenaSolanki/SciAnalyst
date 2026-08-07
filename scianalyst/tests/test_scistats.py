"""Tests for scianalyst.scistats — verified against the reference resources.

Verification targets come from:
* *Real Statistics Using Excel — Examples Workbook (Basics)*,
  Charles Zaiontz (27 Jan 2022): every ``test_*_workbook`` test.
* *Methods of Statistical Inference* decision tree (reference PDF)
  and *Decision Tree: Inferential Statistics* (Grosofsky, Beloit College):
  the ``test_tree_*`` tests walk the encoded trees to the expected tests.
"""
import math

import numpy as np
import pytest

from scianalyst.scistats import (
    DATA1, DATA2, DATA3, DATA4, DATA5, DATA_VAR, SCORES_DESC, SCORES_SKEW,
    BRAND_A, BRAND_B, BRAND_C, FREQ_DATA, ROC_DOSAGE_LIVES, ROC_DOSAGE_DIES,
    OUTLIER_NORMAL, OUTLIER_SYMMETRIC, OUTLIER_SKEWED, MEST_DATA,
    DIVERSITY_1, DIVERSITY_1B, DIVERSITY_2, DIVERSITY_2B, RANK_SCORES,
    WEIGHTED_S, WEIGHTED_W, WEIGHTED_MEAN_S, MULTIPLE_PVALS, POWER_TABLE,
    HD_DATA, GAMMA_TARGETS,
    summary_stats, percentile_inc, percentile_exc, percentrank_inc,
    percentrank_exc, frequency_table_stats, weighted_mean, weighted_median,
    geomean, harmean, shannon_index, brillouin_index, simpson_index,
    diversity_summary, roc_auc_from_counts, auc_hanley_mcneil_se,
    classification_accuracy, mean_sd_fences, huber_m_estimator,
    tukey_biweight, harrell_davis_quantile, power_t_test_n,
    bonferroni_alpha, sidak_alpha, multiple_testing_summary, gamma_fn,
    recommend_inference, walk, INFERENCE_TREE, UNIVARIATE_TREE, tree_to_dict,
)

TOL = 1e-4


def approx(want):
    return pytest.approx(want, rel=TOL, abs=TOL)


# ---------------------------------------------------------------------------
# Workbook-verified numerical targets
# ---------------------------------------------------------------------------

def test_central_data1():
    s = summary_stats(DATA1)          # [5,2,-1,3,7,5,0]
    assert s["count"] == 7
    assert s["mean"] == approx(3)
    assert s["median"] == approx(3)
    assert s["mode"] == approx(5)


def test_var_sheet_data1():
    s = summary_stats(DATA_VAR)       # [5,2,-1,3,4,5,0,2]
    assert s["mean"] == approx(2.5)
    assert s["var_s"] == approx(4.857142857)
    assert s["var_p"] == approx(4.25)
    assert s["std_s"] == approx(2.20389266)
    assert s["std_p"] == approx(2.061552813)
    assert s["devsq"] == approx(34)
    assert s["avedev"] == approx(1.75)
    assert s["q1_inc"] == approx(1.5)
    assert s["q3_inc"] == approx(4.25)
    assert s["q1_exc"] == approx(0.5)
    assert s["q3_exc"] == approx(4.75)


def test_central_data2_data3():
    assert summary_stats(DATA2)["mean"] == approx(2.875)
    assert summary_stats(DATA2)["median"] == approx(2.5)
    assert summary_stats(DATA3)["mean"] == approx(3.75)
    assert summary_stats(DATA3)["median"] == approx(4)
    assert math.isnan(summary_stats(DATA3)["mode"])  # no mode


def test_desc1_sheet():
    s = summary_stats(SCORES_DESC)
    for key, want in [("count", 11), ("mean", 30.818181818), ("se", 4.931933388),
                      ("median", 23), ("mode", 21), ("std_s", 16.35737254),
                      ("var_s", 267.5636364), ("kurtosis", -0.547131093),
                      ("skewness", 0.625138751), ("range", 53), ("min", 8),
                      ("max", 61), ("sum", 339), ("geomean", 26.75471655),
                      ("harmean", 22.65373437), ("aad", 13.43801653),
                      ("mad", 9), ("q1_inc", 21), ("q3_inc", 41.5),
                      ("iqr_inc", 20.5)]:
        assert s[key] == approx(want), key


def test_geomean_harmean():
    assert geomean(DATA4) == approx(63.2455532)
    assert harmean(DATA4) == approx(61.53846154)
    assert geomean(DATA5) == approx(1.074709263)
    assert harmean(DATA5) == approx(1.074418605)


def test_skew_kurt_sheet():
    s = summary_stats(SCORES_SKEW)
    assert s["skewness"] == approx(-0.427051865)
    assert s["kurtosis"] == approx(-0.939792388)


def test_frequency_table():
    f = frequency_table_stats([2, 3, 4, 5], [4, 1, 2, 1])
    assert f["mean"] == approx(3)
    assert f["var"] == approx(1.428571429)
    fi = frequency_table_stats([2, 7, 15, 25], [3, 1, 2, 1])
    assert fi["mean"] == approx(9.714285714)
    assert fi["var"] == approx(79.23809524)


def test_weighted():
    assert weighted_mean(WEIGHTED_MEAN_S, WEIGHTED_W) == approx(5.2)
    assert weighted_median(WEIGHTED_S, WEIGHTED_W) == approx(4)


@pytest.mark.parametrize("p,want", [(0.1, 34.5), (0.2, 40.2), (0.3, 47.7),
                                    (0.4, 54), (0.5, 54.5), (0.6, 58),
                                    (0.7, 62.8), (0.8, 66.4), (0.9, 85),
                                    (1.0, 94)])
def test_percentile_inc(p, want):
    assert percentile_inc(RANK_SCORES, p) == approx(want)


@pytest.mark.parametrize("p,want", [(0.1, 32.6), (0.2, 37), (0.3, 44.4),
                                    (0.4, 54), (0.5, 54.5), (0.6, 59),
                                    (0.7, 64.3), (0.8, 75), (0.9, 91.9)])
def test_percentile_exc(p, want):
    assert percentile_exc(RANK_SCORES, p) == approx(want)


def test_percentrank():
    assert percentrank_inc(RANK_SCORES, 87) == approx(10 / 11)
    assert percentrank_inc(RANK_SCORES, 54) == approx(4 / 11)
    assert percentrank_exc(RANK_SCORES, 94) == approx(12 / 13)
    assert percentrank_exc(RANK_SCORES, 32) == approx(1 / 13)


def test_diversity():
    assert shannon_index(DIVERSITY_1) == approx(0.661988914)
    assert shannon_index(DIVERSITY_1B) == approx(0.287275801)
    assert brillouin_index(DIVERSITY_2) == approx(0.460007662)     # base 10
    assert brillouin_index(DIVERSITY_2B) == approx(0.607603537)
    assert simpson_index(DIVERSITY_2) == approx(0.345703125)
    assert simpson_index(DIVERSITY_2, sample=True) == approx(0.324596774)
    d = diversity_summary(DIVERSITY_2)
    assert d["shannon"] == approx(1.232991727)
    assert d["shannon_max"] == approx(math.log(5))
    assert d["brillouin"] == approx(0.460007662)
    assert d["brillouin_max"] == approx(0.607603537)
    assert d["simpson"] == approx(0.345703125)


def test_roc_auc():
    auc = roc_auc_from_counts(ROC_DOSAGE_LIVES, ROC_DOSAGE_DIES)
    assert auc == approx(0.889514599)
    se = auc_hanley_mcneil_se(auc, 527, 279)
    assert se == approx(0.011096165)


def test_classification_table():
    c = classification_accuracy(ROC_DOSAGE_LIVES, ROC_DOSAGE_DIES, cutoff_bin=5)
    assert c["pred_fail_live"] == approx(413)
    assert c["pred_fail_die"] == approx(58)
    assert c["pred_succ_live"] == approx(114)
    assert c["pred_succ_die"] == approx(221)
    assert c["accuracy"] == approx(0.786600496)


def test_outlier_fences():
    lo, hi = mean_sd_fences(OUTLIER_NORMAL, 2.5)
    assert lo == approx(-21.06243692) and hi == approx(261.06243692)
    lo, hi = mean_sd_fences(OUTLIER_NORMAL, 3)
    assert lo == approx(-49.27492431) and hi == approx(289.27492431)
    lo, hi = mean_sd_fences(OUTLIER_SYMMETRIC, 2.5)
    assert lo == approx(-26.03869755) and hi == approx(276.56501334)
    lo, hi = mean_sd_fences(OUTLIER_SKEWED, 2.5)
    assert lo == approx(-325.81176176) and hi == approx(757.28544597)


@pytest.mark.parametrize("key,want", POWER_TABLE.items())
def test_power_table(key, want):
    power, d, alpha = key
    assert power_t_test_n(power, d, alpha) == want


def test_multiple_testing():
    m = multiple_testing_summary(MULTIPLE_PVALS)
    assert m["bonferroni_alpha"] == approx(0.008333333)
    assert m["sidak_alpha"] == approx(0.008512445)
    assert m["bonferroni_reject"] == [False, True, False, False, False, False]
    assert m["sidak_reject"] == [False, True, False, False, False, False]


def test_gamma():
    for x, want in GAMMA_TARGETS.items():
        assert gamma_fn(x) == approx(want)


def test_harrell_davis():
    ps = np.linspace(0.05, 0.95, 10)
    qs = [harrell_davis_quantile(HD_DATA, p) for p in ps]
    assert all(qs[i] <= qs[i + 1] for i in range(len(qs) - 1))     # monotone
    assert qs[0] >= min(HD_DATA) and qs[-1] <= max(HD_DATA)
    assert harrell_davis_quantile(HD_DATA, 0.5) > np.median(HD_DATA[:9])  # robust to the big tail


def test_robust_estimators_mest_data():
    # Workbook sheet "M-est": mean 46.95, median 49.5 (add-in values were
    # #NAME?, so only sanity bounds are asserted for Huber/biweight).
    assert np.mean(MEST_DATA) == approx(46.95)
    assert np.median(MEST_DATA) == approx(49.5)
    assert 40 < huber_m_estimator(MEST_DATA) < 55
    assert 40 < tukey_biweight(MEST_DATA) < 55


# ---------------------------------------------------------------------------
# Decision-tree walks
# ---------------------------------------------------------------------------

def _leaf(r):
    return r["recommendation"]["test"]


def test_tree_one_sample():
    r = recommend_inference(n_variables="one", one_sample=True, normality=True,
                            variance_known=False)
    assert _leaf(r) == "One-sample t test"
    assert r["recommendation"]["reference"] == "pp. 224-225"
    r = recommend_inference(n_variables="one", one_sample=True, normality=True,
                            variance_known=True)
    assert _leaf(r) == "One-sample z test"
    r = recommend_inference(n_variables="one", one_sample=True,
                            distribution="binomial")
    assert _leaf(r) == "One-sample binomial test"
    r = recommend_inference(n_variables="one", one_sample=True,
                            distribution="poisson")
    assert _leaf(r) == "One-sample Poisson test"


def test_tree_two_sample():
    r = recommend_inference(n_variables="one", one_sample=False,
                            samples_independent=False)
    assert _leaf(r) == "Paired t test"
    r = recommend_inference(n_variables="one", one_sample=False,
                            samples_independent=True, variances_equal=False)
    assert _leaf(r).startswith("Two-sample t test with unequal")
    r = recommend_inference(n_variables="one", one_sample=False,
                            samples_independent=True, variances_equal=True)
    assert _leaf(r).startswith("Two-sample t test with equal")


def test_tree_relationship():
    r = recommend_inference(n_variables="two", variable_types="both_continuous",
                            goal="correlation", normality=True)
    assert _leaf(r) == "Pearson correlation"
    r = recommend_inference(n_variables="two", variable_types="both_continuous",
                            goal="correlation", normality=False)
    assert _leaf(r) == "Rank correlation (Spearman)"
    r = recommend_inference(n_variables="two", variable_types="both_continuous",
                            goal="predict")
    assert _leaf(r) == "Simple linear regression"


def test_tree_anova():
    r = recommend_inference(n_variables="two", variable_types="one_cont_one_cat",
                            normality=True, n_categories=1)
    assert _leaf(r) == "One-way ANOVA"
    r = recommend_inference(n_variables="two", variable_types="one_cont_one_cat",
                            normality=True, n_categories=2)
    assert _leaf(r) == "Two-way ANOVA"
    r = recommend_inference(n_variables="two", variable_types="one_cont_one_cat",
                            normality=False)
    assert _leaf(r) == "Kruskal-Wallis test"


def test_tree_categorical():
    r = recommend_inference(n_variables="two", variable_types="both_categorical",
                            association="association", categorical_table="2x2",
                            expected_ge_5=False)
    assert _leaf(r) == "Fisher's exact test"
    r = recommend_inference(n_variables="two", variable_types="both_categorical",
                            association="association", categorical_table="2x2",
                            expected_ge_5=True)
    assert _leaf(r) == "χ² test of independence (contingency table)"
    r = recommend_inference(n_variables="two", variable_types="both_categorical",
                            association="association", categorical_table="2xk",
                            confounding=True)
    assert _leaf(r) == "Mantel-Haenszel test (trend with confounding)"
    r = recommend_inference(n_variables="two", variable_types="both_categorical",
                            association="reproducibility")
    assert _leaf(r) == "Kappa statistic (reproducibility)"


def test_tree_survival():
    r = recommend_inference(n_variables="two", survival="compare_two")
    assert _leaf(r) == "Log-rank test"
    r = recommend_inference(n_variables="two", survival="risk_factors",
                            weibull=False)
    assert _leaf(r) == "Cox proportional-hazards model"
    r = recommend_inference(n_variables="two", survival="risk_factors",
                            weibull=True)
    assert _leaf(r) == "Parametric survival (Weibull)"


def test_tree_multivar():
    r = recommend_inference(n_variables="more", outcome_type="binary")
    assert _leaf(r) == "Multiple logistic regression"
    r = recommend_inference(n_variables="more", outcome_type="continuous")
    assert _leaf(r) == "Multiple regression methods"


def test_univariate_tree():
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=True, normality=True)
    assert _leaf(r) == "Independent-samples t-test"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=True, normality=False)
    assert _leaf(r) == "Mann-Whitney U test"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=False, normality=False)
    assert _leaf(r) == "Wilcoxon signed-rank test"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="both_nominal")
    assert _leaf(r) == "χ² test of independence"
    r = recommend_inference(tree="univariate", n_variables="one",
                            variable_types="nominal")
    assert _leaf(r) == "χ² goodness-of-fit test"


def test_univariate_tree_3plus_levels():
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=True, normality=True, n_levels=3)
    assert _leaf(r) == "One-way between-subjects ANOVA"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=True, normality=False, n_levels=3)
    assert _leaf(r) == "Kruskal-Wallis test"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=False, normality=True, n_levels=3)
    assert _leaf(r) == "One-way within-subjects ANOVA (repeated measures)"
    r = recommend_inference(tree="univariate", n_variables="two",
                            variable_types="one_nom_one_int",
                            samples_independent=False, normality=False, n_levels=3)
    assert _leaf(r) == "Friedman test"


def test_walk_friedman():
    steps = walk(UNIVARIATE_TREE, {
        "start": "Relationship between 2 variables",
        "two_var_rel": "One nominal, one interval/ratio",
        "group_compare": "3 or more levels",
        "three_levels": "Within subjects",
        "three_within": "No (ordinal/non-normal)",
    })
    assert steps[-1]["test"] == "Friedman test"


def test_walk_stops_without_answer():
    steps = walk(INFERENCE_TREE, {"start": "One"})
    assert steps[-1]["stopped"] is True


def test_tree_serialisation():
    d = tree_to_dict("inference")
    assert d["start"] == "start"
    assert len(d["nodes"]) > 20 and len(d["leaves"]) > 25
    for node in d["nodes"].values():
        for opt in node["options"]:
            assert opt["next"] in d["nodes"] or opt["next"] in d["leaves"]
    d2 = tree_to_dict("univariate")
    assert len(d2["nodes"]) > 10 and len(d2["leaves"]) > 15
    for node in d2["nodes"].values():
        for opt in node["options"]:
            assert opt["next"] in d2["nodes"] or opt["next"] in d2["leaves"]
