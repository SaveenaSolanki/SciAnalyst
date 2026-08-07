"""StatTest adversarial & coverage tests (§41 + routing coverage).

The ten adversarial cases from §41 must route correctly and must NOT make
the common statistical errors they describe.
"""
import json

import numpy as np
import pandas as pd
import pytest

from scianalyst.stattest import (
    recommend, analyze, report, build_design, classify_goal, choose_analysis,
    test_names, get_test, REGISTRY,
)
from scianalyst.stattest.support import (
    cohens_d, hedges_g, cohens_dz, rank_biserial, mean_diff_ci, paired_diff_ci,
    pearson_ci, correct_pvalues, pvalue_string,
)


def rec(**kw):
    return recommend(**kw)


# ---------------------------------------------------------------------------
# §41 adversarial cases
# ---------------------------------------------------------------------------

def test_case1_three_groups_not_pairwise_ttests():
    r = rec(question="Do the three treatments differ?", outcome_variable="y",
            outcome_type="continuous", predictor_variable="group",
            predictor_type="categorical", number_of_groups=3,
            independent_or_paired="independent", sample_size_total=60,
            sample_size_by_group={"A": 20, "B": 20, "C": 20},
            experimental_unit="animal")
    assert r.primary_test in ("welch_anova", "one_way_anova", "kruskal_wallis")
    assert r.primary_test != "welch_t_test"          # NOT pairwise t-tests
    assert r.posthoc in ("games_howell", "tukey_hsd", "dunn")
    assert r.multiple_testing is not None


def test_case2_paired_not_independent():
    r = rec(question="Does the treatment change the outcome?",
            outcome_variable="y", outcome_type="continuous",
            predictor_variable="time", predictor_type="categorical",
            number_of_groups=2, independent_or_paired="paired",
            subject_identifier="subject", sample_size_total=20,
            experimental_unit="patient")
    assert r.primary_test == "paired_t"
    assert r.paired is True
    assert r.primary_test != "welch_t_test"


def test_case3_pseudoreplication():
    r = rec(question="Do mutant cells differ from wild-type?",
            outcome_variable="expression", outcome_type="continuous",
            predictor_variable="genotype", predictor_type="categorical",
            number_of_groups=2, independent_or_paired="independent",
            sample_size_total=300, n_biological=3, experimental_unit="mouse")
    assert any("Pseudoreplication" in w for w in r.warnings)


def test_case4_unequal_variance_welch_default():
    r = rec(question="Do the two groups differ?", outcome_variable="y",
            outcome_type="continuous", predictor_variable="group",
            predictor_type="categorical", number_of_groups=2,
            independent_or_paired="independent", sample_size_total=30,
            sample_size_by_group={"A": 10, "B": 20}, experimental_unit="subject",
            distribution_family="unequal_variances")
    assert r.primary_test == "welch_t_test"
    assert "F test" not in r.why or "not" in r.why   # no mandatory F-test gate


def test_case5_survival_not_ttest():
    r = rec(question="Does drug improve overall survival?",
            outcome_variable="os", outcome_type="time_to_event",
            predictor_variable="treatment", predictor_type="categorical",
            time_to_event=True, censored_data=True,
            independent_or_paired="independent", sample_size_total=200,
            experimental_unit="patient")
    assert r.primary_test in ("log_rank", "cox")
    assert r.effect_size == "hazard_ratio"


def test_case6_sparse_table_fisher():
    r = rec(question="Is response associated with treatment?",
            outcome_variable="response", outcome_type="binary",
            predictor_variable="treatment", predictor_type="categorical",
            number_of_groups=2, independent_or_paired="independent",
            expected_cell_counts="sparse", sample_size_total=12,
            sample_size_by_group={"A": 6, "B": 6}, experimental_unit="patient")
    assert r.primary_test == "fisher_exact"


def test_case7_large_n_not_auto_nonparametric():
    r = rec(question="Do the groups differ?", outcome_variable="y",
            outcome_type="continuous", predictor_variable="group",
            predictor_type="categorical", number_of_groups=2,
            independent_or_paired="independent", sample_size_total=10000,
            sample_size_by_group={"A": 5000, "B": 5000},
            experimental_unit="subject")
    assert r.primary_test == "welch_t_test"           # NOT auto Mann-Whitney


def test_case8_many_tests_fdr():
    r = rec(question="Which of 500 genes change between conditions?",
            outcome_variable="pvals", outcome_type="continuous",
            multiple_testing_context="many", number_of_hypotheses=500)
    assert r.primary_test == "fdr_correction"
    assert r.multiple_testing == "benjamini_hochberg"


def test_case9_correlation_no_causality():
    r = rec(question="Is height associated with weight?",
            outcome_variable="weight", outcome_type="continuous",
            predictor_variable="height", predictor_type="continuous",
            inferential_goal="measure_association", study_design="observational",
            independent_or_paired="independent", sample_size_total=100,
            experimental_unit="person")
    assert r.primary_test == "pearson"
    assert any("caus" in w.lower() for w in r.warnings)


def test_case10_paired_binary_mcnemar():
    r = rec(question="Does the intervention change responder status in the same patients?",
            outcome_variable="responder", outcome_type="binary",
            predictor_variable="timepoint", predictor_type="categorical",
            number_of_groups=2, independent_or_paired="paired",
            subject_identifier="patient", sample_size_total=30,
            experimental_unit="patient")
    assert r.primary_test == "mcnemar"
    assert r.primary_test != "chi_square"


# ---------------------------------------------------------------------------
# Routing coverage (§6-16)
# ---------------------------------------------------------------------------

def test_one_sample_engines():
    assert rec(question="Compare the mean with 100", outcome_variable="y",
               outcome_type="continuous", inferential_goal="compare_one_sample_reference",
               independent_or_paired="independent",
               sample_size_total=30).primary_test == "one_sample_t"
    assert rec(question="Compare the mean with 100", outcome_variable="y",
               outcome_type="continuous", inferential_goal="compare_one_sample_reference",
               distribution_family="known_variance",
               independent_or_paired="independent",
               sample_size_total=30).primary_test == "one_sample_z"
    assert rec(question="Estimate the proportion", outcome_variable="p",
               outcome_type="binary", inferential_goal="compare_one_sample_reference",
               independent_or_paired="independent",
               sample_size_total=50).primary_test == "binomial_test"


def test_regression_families_by_outcome():
    base = dict(independent_or_paired="independent", sample_size_total=200,
                experimental_unit="patient")
    assert rec(question="predict relapse", outcome_variable="relapse",
               outcome_type="binary", predictor_variable="age",
               predictor_type="continuous", inferential_goal="predict_binary",
               **base).primary_test == "logistic_regression"
    assert rec(question="predict grade", outcome_variable="grade",
               outcome_type="ordinal", predictor_variable="dose",
               predictor_type="continuous", inferential_goal="predict_ordinal",
               **base).primary_test == "ordinal_regression"
    assert rec(question="predict mutations", outcome_variable="mut",
               outcome_type="count", predictor_variable="dose",
               predictor_type="continuous", inferential_goal="predict_count",
               **base).primary_test == "poisson_regression"
    assert rec(question="predict y", outcome_variable="y", outcome_type="continuous",
               predictor_variable="x", predictor_type="continuous",
               inferential_goal="predict_continuous", **base).primary_test == "multiple_regression"


def test_agreement_and_rate_and_mixed():
    assert rec(question="Do raters agree?", outcome_variable="diagnosis",
               outcome_type="nominal", predictor_variable="rater2",
               predictor_type="categorical", inferential_goal="agreement_reproducibility",
               independent_or_paired="paired", sample_size_total=50,
               experimental_unit="patient").primary_test == "cohen_kappa"
    r = rec(question="Compare infection rates per patient-year",
            outcome_variable="infections", outcome_type="rate",
            predictor_variable="group", predictor_type="categorical",
            number_of_groups=2, rate_data=True, exposure_time="py",
            independent_or_paired="independent", sample_size_total=400,
            experimental_unit="patient")
    assert r.primary_test == "poisson_rate"
    r = rec(question="How does the outcome change over visits?",
            outcome_variable="y", outcome_type="continuous",
            predictor_variable="visit", predictor_type="categorical",
            number_of_groups=4, independent_or_paired="repeated",
            repeated_measures=True, subject_identifier="patient",
            sample_size_total=80, experimental_unit="patient")
    assert r.primary_test == "linear_mixed_model"


def test_missing_info_returns_ask():
    r = rec(question="Do treatments differ?", outcome_variable="y",
            predictor_variable="group")
    assert r.primary_test == "ask_for_information"
    assert r.confidence == "LOW"


def test_question_parser():
    goal, _ = classify_goal("Does drug improve overall survival?")
    assert goal == "time_to_event_survival"
    goal, _ = classify_goal("Is height associated with weight?")
    assert goal == "measure_association"
    goal, _ = classify_goal("Do two groups differ in expression?")
    assert goal == "compare_two_groups"


# ---------------------------------------------------------------------------
# Registry integrity (§40)
# ---------------------------------------------------------------------------

REQUIRED_TESTS = [
    "one_sample_t", "paired_t", "welch_t_test", "wilcoxon_signed_rank",
    "mann_whitney_u", "one_way_anova", "welch_anova", "repeated_measures_anova",
    "kruskal_wallis", "friedman", "pearson", "spearman", "kendall",
    "simple_linear_regression", "multiple_regression", "logistic_regression",
    "ordinal_regression", "poisson_regression", "negative_binomial_regression",
    "chi_square", "fisher_exact", "mcnemar", "cochran_armitage",
    "mantel_haenszel", "cohen_kappa", "icc", "log_rank", "cox",
    "linear_mixed_model", "glmm", "gee",
]

def test_registry_contains_required_tests():
    names = set(test_names())
    for t in REQUIRED_TESTS:
        assert t in names, f"missing registry entry: {t}"


def test_registry_entries_have_metadata():
    for name in REQUIRED_TESTS:
        entry = get_test(name)
        for key in ("family", "assumptions", "effect_sizes", "alternatives"):
            assert key in entry, f"{name} missing {key}"


# ---------------------------------------------------------------------------
# Machine-readable JSON (§39)
# ---------------------------------------------------------------------------

def test_json_output_shape():
    r = rec(question="Do two groups differ?", outcome_variable="y",
            outcome_type="continuous", predictor_variable="group",
            predictor_type="categorical", number_of_groups=2,
            independent_or_paired="independent", sample_size_total=40,
            sample_size_by_group={"A": 20, "B": 20}, experimental_unit="mouse")
    j = json.loads(json.dumps(r.to_dict()))
    assert j["analysis_family"] == "two_group_continuous"
    assert j["primary_test"] == "welch_t_test"
    assert j["paired"] is False
    assert j["alternative_test"] == "mann_whitney_u"
    assert j["effect_size"] == "hedges_g"
    assert j["confidence_interval"] == 0.95
    assert isinstance(j["assumptions"], list) and j["assumptions"]
    assert isinstance(j["visualization"], list) and j["visualization"]
    assert j["confidence"] in ("HIGH", "MODERATE", "LOW")


# ---------------------------------------------------------------------------
# Report format (§32)
# ---------------------------------------------------------------------------

def test_report_sections():
    r = rec(question="Do two groups differ?", outcome_variable="y",
            outcome_type="continuous", predictor_variable="group",
            predictor_type="categorical", number_of_groups=2,
            independent_or_paired="independent", sample_size_total=40,
            experimental_unit="mouse")
    rep = report(r)
    for sec in ["### Statistical question", "### Design recognized",
                "### Recommended primary analysis", "### Why this is appropriate",
                "### Null hypothesis", "### Alternative hypothesis",
                "### Assumptions", "### Assumption diagnostics",
                "### Robust alternative", "### Effect size",
                "### Confidence interval", "### Post-hoc analysis",
                "### Multiple-testing correction", "### Recommended visualization",
                "### Interpretation guidance", "### Methods-ready sentence",
                "### Optional code", "### Warnings", "### Selection confidence"]:
        assert sec in rep, sec


# ---------------------------------------------------------------------------
# Mode B (data-aware)
# ---------------------------------------------------------------------------

def test_mode_b_welch_anova():
    rng = np.random.default_rng(7)
    df = pd.DataFrame({
        "subject": np.arange(1, 61),
        "group": np.repeat(["A", "B", "C"], 20),
        "y": np.concatenate([rng.normal(10, 2, 20), rng.normal(12, 2, 20),
                             rng.normal(14, 3, 20)]),
    })
    res = analyze(df, question="Does y differ across groups?", outcome="y",
                  predictors=["group"], subject_identifier="subject",
                  outcome_type="continuous", predictor_type="categorical",
                  number_of_groups=3, independent_or_paired="independent",
                  experimental_unit="animal")
    ex = res["execution"]
    assert ex["fitted"] is True
    assert ex["statistic"] > 0 and ex["p_value"] < 1e-4
    assert ex["group_sizes"] == [20, 20, 20]
    assert "posthoc" in ex and len(ex["posthoc"]) >= 3
    assert "normality" in ex["diagnostics"]


def test_mode_b_welch_two_group_with_ci():
    rng = np.random.default_rng(3)
    df = pd.DataFrame({
        "group": np.repeat(["A", "B"], 15),
        "y": np.concatenate([rng.normal(5, 1, 15), rng.normal(6, 3, 15)]),
    })
    res = analyze(df, question="Do A and B differ?", outcome="y",
                  predictors=["group"], outcome_type="continuous",
                  predictor_type="categorical", number_of_groups=2,
                  independent_or_paired="independent", experimental_unit="subject")
    ex = res["execution"]
    assert ex["fitted"] is True
    assert "hedges_g" in ex and "ci_95" in ex
    lo, hi = ex["ci_95"]
    assert lo < hi


def test_mode_b_regression():
    rng = np.random.default_rng(11)
    x = rng.normal(0, 1, 100)
    z = rng.normal(0, 1, 100)
    df = pd.DataFrame({"x": x, "z": z,
                       "y": 2 + 1.5 * x - 0.5 * z + rng.normal(0, 1, 100)})
    res = analyze(df, question="What predicts y?", outcome="y",
                  predictors=["x", "z"], outcome_type="continuous",
                  predictor_type="continuous", inferential_goal="predict_continuous",
                  independent_or_paired="independent", experimental_unit="subject")
    ex = res["execution"]
    assert ex["fitted"] is True
    assert abs(ex["coefficients"]["x"] - 1.5) < 0.4
    assert abs(ex["coefficients"]["z"] + 0.5) < 0.4
    assert ex["r_squared"] > 0.5


def test_mode_b_variable_detection():
    df = pd.DataFrame({
        "subject_id": [1, 2, 3, 4],
        "group": ["A", "B", "A", "B"],
        "sex": [0, 1, 0, 1],
        "score": [1, 2, 3, 4],
        "value": [1.5, 2.5, 3.5, 4.5],
        "event_count": [0, 3, 1, 5],
    })
    res = analyze(df, question="?", outcome="value", predictors=["group"],
                  subject_identifier="subject_id", independent_or_paired="independent",
                  experimental_unit="subject")
    types = {k: v["type"] for k, v in res["design"]["variables"].items()}
    assert types["subject_id"] == "identifier"
    assert types["group"] in ("binary", "nominal")
    assert types["sex"] == "binary"
    assert types["score"] in ("ordinal", "nominal")
    assert types["value"] == "continuous"
    assert types["event_count"] in ("count", "continuous")


# ---------------------------------------------------------------------------
# Effect sizes / p-value formatting
# ---------------------------------------------------------------------------

def test_effect_sizes():
    rng = np.random.default_rng(0)
    a = rng.normal(0, 1, 50)
    b = rng.normal(1, 1, 50)
    d = cohens_d(a, b)
    g = hedges_g(a, b)
    assert abs(abs(d) - 1.0) < 0.4
    assert abs(g) < abs(d) + 1e-9          # Hedges' g is bias-corrected
    dz = cohens_dz(rng.normal(0, 1, 30))
    assert abs(dz) < 1
    rb = rank_biserial(a, a + 1)
    assert abs(rb) > 0.5


def test_cis_and_pvalue_format():
    rng = np.random.default_rng(1)
    a, b = rng.normal(0, 1, 20), rng.normal(1, 1, 20)
    lo, hi = mean_diff_ci(a.tolist(), b.tolist())
    assert lo < hi
    lo, hi = paired_diff_ci((b - a).tolist())
    assert lo < hi
    r = 0.7
    lo, hi = pearson_ci(r, 50)
    assert lo < r < hi
    assert pvalue_string(0.032) == "p = 0.032"
    assert pvalue_string(0.0005) == "p < 0.001"
    assert pvalue_string(None) == "p not available"


def test_multiple_testing_correction():
    out = correct_pvalues([0.01, 0.02, 0.5, 0.6], method="benjamini_hochberg")
    assert out["adjusted_p"][0] <= out["raw_p"][0] * 4 / 1 + 1e-12
    assert out["reject"][0] is True
    assert out["reject"][2] is False


def test_goal_classification_deterministic():
    goals = [
        ("Does drug improve overall survival?", "time_to_event_survival"),
        ("Is height associated with weight?", "measure_association"),
        ("Compare response rate between two treatments", "analyze_proportions"),
        ("Do three genotypes differ in growth?", "compare_more_than_two_groups"),
        ("Are two raters in agreement?", "agreement_reproducibility"),
        ("What predicts hospital readmission?", "predict_binary"),
    ]
    for q, want in goals:
        g, _ = classify_goal(q)
        assert g == want, (q, g, want)
