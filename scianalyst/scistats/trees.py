"""Statistical inference decision trees.

Two reference trees are encoded here as structured data:

1. ``INFERENCE_TREE`` — the *Methods of Statistical Inference* decision tree
   (from the reference PDF of that name; page references follow the BMJ
   "Statistics at Square One" style, e.g. pp. 224-225 for the one-sample
   t test). Covers one-sample, two-sample, ANOVA/ANCOVA, regression,
   categorical-data, incidence-rate and survival branches.

2. ``UNIVARIATE_TREE`` — the *Decision Tree: Inferential Statistics* by
   Alexis Grosofsky, Ph.D. (Beloit College, revised 1/09). A compact
   univariate tree: nominal (non-parametric) vs ordinal vs
   interval/ratio (parametric) techniques, between- vs within-subjects.

Both trees are executable: pass answers to :func:`walk` or use the
convenience wrapper :func:`recommend_inference`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Leaf = a concrete statistical test / method
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TestLeaf:
    id: str
    test: str
    family: str                      # one-sample | two-sample | k-sample | association | regression | survival | categorical
    scipy: str                       # scipy.stats call template
    assumptions: tuple[str, ...]
    effect_size: str
    reference: str                   # source page / section reference
    code: str = ""                   # ready-to-run python snippet
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "test": self.test, "family": self.family,
            "scipy": self.scipy, "assumptions": list(self.assumptions),
            "effect_size": self.effect_size, "reference": self.reference,
            "code": self.code, "notes": self.notes,
            "leaf": True,
        }


@dataclass(frozen=True)
class QuestionNode:
    id: str
    question: str
    options: tuple[tuple[str, str], ...]   # (option label, next node id)
    hint: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "question": self.question,
            "options": [{"label": l, "next": n} for l, n in self.options],
            "hint": self.hint, "leaf": False,
        }


# ---------------------------------------------------------------------------
# The "Methods of Statistical Inference" tree (source PDF)
# ---------------------------------------------------------------------------

P_ONE_T = "pp. 224-225"
P_ONE_Z = "pp. 228-229"
P_VAR_CHISQ = "pp. 246-247"
P_NORM_APPROX = "p. 253"
P_EXACT = "pp. 250-251"
P_NONPAR = "pp. 341, 348"
P_BINOM = "pp. 261, 263-264"
P_POISSON = "p. 261"
P_PAIRED_T = "p. 282"
P_F_TEST = "p. 288"
P_UNEQUAL_T = "p. 299"
P_F_VAR = "p. 295"
P_MCNEMAR = "pp. 397, 399"
P_FISHER = "p. 391"
P_PERSON_TIME = "p. 354"
P_PEARSON = "pp. 487, 491"
P_RANK_CORR = "pp. 529-530"
P_SIMPLE_LIN = "pp. 463, 468"
P_ANOVA_1WAY = "pp. 552-579"
P_ANOVA_2WAY = "p. 596"
P_ANOVA_HIGHER = "pp. 596, 605"
P_ANCOVA = "pp. 594-596"
P_KW = "pp. 596-598"
P_CONTINGENCY = "pp. 382, 415"
P_CHISQ_RC = "p. 415"
P_KAPPA = "p. 432"
P_MULT_REGR = "pp. 502-519"
P_LOGISTIC = "p. 674"
P_1S_INC = "pp. 779-780"
P_2S_INC = "pp. 783, 786, 794"
P_INC_TREND = "p. 806"
P_LOGRANK = "p. 821"
P_COX = "p. 825"
P_WEIBULL = "pp. 847-854"
P_CHISQ_TREND = "pp. 418, 670"
P_CHISQ_HET = "p. 415"


def _leaf(id_: str, test: str, family: str, scipy: str, assumptions,
          effect_size: str, reference: str, code: str = "", notes: str = "") -> TestLeaf:
    return TestLeaf(id=id_, test=test, family=family, scipy=scipy,
                    assumptions=tuple(assumptions), effect_size=effect_size,
                    reference=reference, code=code, notes=notes)


LEAVES: dict[str, TestLeaf] = {l.id: l for l in [
    # ---- one-sample ------------------------------------------------------
    _leaf("one_z", "One-sample z test", "one-sample", "scipy.stats.norm",
          ["Normal distribution or CLT holds", "Variance is known", "Random sample"],
          "Cohen's d", P_ONE_Z,
          code="z = (xbar - mu0) / (sigma / sqrt(n)); p = 2*scipy.stats.norm.sf(abs(z))"),
    _leaf("one_t", "One-sample t test", "one-sample", "scipy.stats.ttest_1samp",
          ["Normal distribution or CLT holds", "Variance unknown (estimated from sample)", "Random sample"],
          "Cohen's d", P_ONE_T,
          code="scipy.stats.ttest_1samp(x, popmean=mu0)"),
    _leaf("one_chisq_var", "One-sample χ² test for variances", "one-sample",
          "scipy.stats.chi2",
          ["Normal distribution (test is very sensitive to non-normality)"],
          "—", P_VAR_CHISQ,
          code="chi2 = (n-1) * s2 / sigma0**2; p = 2*scipy.stats.chi2.sf(chi2, df=n-1)",
          notes="Caution: this test is very sensitive to non-normality."),
    _leaf("one_binom", "One-sample binomial test", "one-sample", "scipy.stats.binomtest",
          ["Binary outcome", "Independent observations", "Fixed probability under H0"],
          "Risk difference / odds ratio", P_BINOM,
          code="scipy.stats.binomtest(k, n, p=0.5)"),
    _leaf("one_poisson", "One-sample Poisson test", "one-sample", "scipy.stats.poisson",
          ["Count data", "Events occur independently at a constant rate"],
          "Rate ratio", P_POISSON,
          code="scipy.stats.poisson.ppf / pmf for exact interval on the rate"),
    _leaf("nonparam_general", "Nonparametric methods (general)", "one-sample",
          "scipy.stats (sign / wilcoxon / bootstrap)",
          ["Does not assume a specific underlying distribution"],
          "Rank-based measures", P_NONPAR,
          code="scipy.stats.wilcoxon(x)  # one-sample / paired analogue",
          notes="Use another underlying distribution or nonparametric methods."),
    _leaf("exact_methods", "Exact methods (when normal approximation invalid)", "one-sample",
          "scipy.stats.binomtest / exact Poisson intervals",
          ["Small samples where the normal approximation fails"],
          "—", P_EXACT),
    _leaf("normal_theory", "Normal-theory methods", "one-sample",
          "scipy.stats.norm / t",
          ["Normal approximation valid"], "—", P_NORM_APPROX),

    # ---- two-sample ------------------------------------------------------
    _leaf("paired_t", "Paired t test", "two-sample", "scipy.stats.ttest_rel",
          ["Paired/matched observations", "Normality of differences", "Random sample"],
          "Cohen's d (paired)", P_PAIRED_T,
          code="scipy.stats.ttest_rel(before, after)"),
    _leaf("two_t_equal", "Two-sample t test with equal variances", "two-sample",
          "scipy.stats.ttest_ind(equal_var=True)",
          ["Independent samples", "Normality or CLT", "Equal variances (F test not significant)"],
          "Cohen's d", P_F_TEST,
          code="scipy.stats.ttest_ind(g1, g2, equal_var=True)"),
    _leaf("two_t_unequal", "Two-sample t test with unequal variances (Welch)", "two-sample",
          "scipy.stats.ttest_ind(equal_var=False)",
          ["Independent samples", "Normality or CLT", "Unequal variances (F test significant)"],
          "Cohen's d (Welch)", P_UNEQUAL_T,
          code="scipy.stats.ttest_ind(g1, g2, equal_var=False)"),
    _leaf("two_f_var", "Two-sample F test to compare variances", "two-sample",
          "scipy.stats.f / scipy.stats.levene",
          ["Normality", "Independent samples"],
          "Variance ratio", P_F_VAR,
          code="F = s1**2 / s2**2; p = 2*scipy.stats.f.sf(F, dfn, dfd)",
          notes="Caution: F test is very sensitive to non-normality; prefer Levene's test."),
    _leaf("mcnemar", "McNemar's test", "two-sample", "scipy.stats (chi2 based)",
          ["Paired binary outcomes", "Dependent samples"],
          "Odds ratio (paired)", P_MCNEMAR,
          code="mcnemar  # via scipy.stats.contingency or statsmodels"),
    _leaf("fisher_exact", "Fisher's exact test", "two-sample", "scipy.stats.fisher_exact",
          ["2×2 table", "Independent samples", "Small expected counts (<5)"],
          "Odds ratio", P_FISHER,
          code="scipy.stats.fisher_exact(table)"),
    _leaf("chisq_indep", "χ² test of independence (contingency table)", "two-sample",
          "scipy.stats.chi2_contingency",
          ["Expected count ≥ 5 in each cell", "Independent observations", "Random sampling"],
          "Cramér's V", P_CONTINGENCY,
          code="scipy.stats.chi2_contingency(table)"),
    _leaf("person_time", "Person-time / incidence-rate methods", "two-sample",
          "scipy.stats.poisson / rate tests",
          ["Rates over person-time follow Poisson process"],
          "Rate ratio", P_PERSON_TIME),

    # ---- k-sample / ANOVA ------------------------------------------------
    _leaf("anova_1way", "One-way ANOVA", "k-sample", "scipy.stats.f_oneway",
          ["Independent groups", "Normality or CLT", "Homogeneity of variance"],
          "η² (eta-squared)", P_ANOVA_1WAY,
          code="scipy.stats.f_oneway(*groups)"),
    _leaf("anova_2way", "Two-way ANOVA", "k-sample",
          "statsmodels.formula.api.ols + anova_lm",
          ["Independent observations", "Normality", "Homogeneity of variance", "No interaction misspecification"],
          "Partial η²", P_ANOVA_2WAY,
          code="smf.ols('y ~ C(a) + C(b) + C(a):C(b)', data).fit()"),
    _leaf("anova_higher", "Higher-way ANOVA", "k-sample",
          "statsmodels ols with higher-order factors",
          ["Independence", "Normality", "Homogeneity of variance"],
          "Partial η²", P_ANOVA_HIGHER),
    _leaf("ancova_1way", "One-way ANCOVA", "k-sample",
          "statsmodels ols with covariates",
          ["Normality", "Homogeneity of regression slopes", "Linear relationship with covariate"],
          "Partial η²", P_ANCOVA),
    _leaf("ancova_2way", "Two-way ANCOVA", "k-sample",
          "statsmodels ols with factors + covariates",
          ["Normality", "Homogeneity of regression slopes"],
          "Partial η²", P_ANCOVA),
    _leaf("kruskal_wallis", "Kruskal-Wallis test", "k-sample", "scipy.stats.kruskal",
          ["Independent groups", "Ordinal or continuous outcome", "Same-shaped distributions"],
          "ε² (epsilon-squared)", P_KW,
          code="scipy.stats.kruskal(*groups)"),

    # ---- relationship / regression --------------------------------------
    _leaf("pearson", "Pearson correlation", "association", "scipy.stats.pearsonr",
          ["Both variables continuous and bivariate normal", "Linear relationship", "No influential outliers"],
          "r (with 95% CI)", P_PEARSON,
          code="scipy.stats.pearsonr(x, y)"),
    _leaf("rank_corr", "Rank correlation (Spearman)", "association", "scipy.stats.spearmanr",
          ["Both variables ordinal or continuous but not normal", "Monotonic relationship"],
          "ρ (rho)", P_RANK_CORR,
          code="scipy.stats.spearmanr(x, y)"),
    _leaf("simple_lin", "Simple linear regression", "regression",
          "scipy.stats.linregress",
          ["Linear relationship", "Independence of errors", "Homoscedasticity", "Normality of residuals"],
          "R², slope, Pearson r", P_SIMPLE_LIN,
          code="scipy.stats.linregress(x, y)"),
    _leaf("mult_regr", "Multiple regression methods", "regression",
          "statsmodels.OLS",
          ["Linear relationship", "Independence of errors", "Homoscedasticity", "No severe multicollinearity"],
          "R², partial slopes", P_MULT_REGR),
    _leaf("logistic", "Multiple logistic regression", "regression",
          "statsmodels.Logit",
          ["Binary outcome", "Independence", "Linearity of log-odds for continuous predictors"],
          "Odds ratios", P_LOGISTIC),
    _leaf("kappa", "Kappa statistic (reproducibility)", "association",
          "sklearn.metrics.cohen_kappa_score",
          ["Categorical ratings from two raters"],
          "Cohen's κ", P_KAPPA,
          code="sklearn.metrics.cohen_kappa_score(r1, r2)"),

    # ---- categorical tables ----------------------------------------------
    _leaf("chisq_rc", "χ² test for R×C tables", "categorical",
          "scipy.stats.chi2_contingency",
          ["Expected count ≥ 5 in each cell", "Independent observations"],
          "Cramér's V", P_CHISQ_RC,
          code="scipy.stats.chi2_contingency(table)"),
    _leaf("chisq_trend", "χ² test for trend over k binomial proportions", "categorical",
          "statsmodels.stats.proportion (trend) / Mantel extension",
          ["Ordered exposure groups", "No confounding (else Mantel-Haenszel)"],
          "Mantel-Haenszel odds ratio", P_CHISQ_TREND),
    _leaf("chisq_het", "χ² test for heterogeneity (2×k tables)", "categorical",
          "scipy.stats.chi2_contingency",
          ["Independent samples", "Expected counts adequate"],
          "Cramér's V", P_CHISQ_HET),

    # ---- incidence rates & survival --------------------------------------
    _leaf("one_incidence", "One-sample test for incidence rates", "survival",
          "scipy.stats.poisson",
          ["Events follow Poisson process", "Constant rate under H0"],
          "Rate ratio", P_1S_INC),
    _leaf("two_incidence", "Two-sample test for comparison of incidence rates", "survival",
          "rate comparison (Poisson / exact)",
          ["Rates constant over time", "No confounding (else stratified person-time)"],
          "Rate ratio", P_2S_INC),
    _leaf("incidence_trend", "Test of trend over exposure groups (incidence)", "survival",
          "trend test for rates",
          ["Ordered exposure groups", "Constant rates"],
          "Rate ratio per step", P_INC_TREND),
    _leaf("logrank", "Log-rank test", "survival",
          "lifelines.statistics.logrank_test",
          ["Independent censoring", "Proportional hazards (roughly)", "2 groups with limited covariate control"],
          "Hazard ratio", P_LOGRANK,
          code="lifelines.statistics.logrank_test(t, e, groups)"),
    _leaf("cox", "Cox proportional-hazards model", "survival",
          "lifelines.CoxPHFitter",
          ["Proportional hazards (check Schoenfeld residuals)", "Independent censoring"],
          "Adjusted hazard ratios", P_COX,
          code="lifelines.CoxPHFitter().fit(df, duration_col='t', event_col='e')"),
    _leaf("weibull", "Parametric survival (Weibull)", "survival",
          "lifelines.WeibullFitter",
          ["Survival curve follows a Weibull distribution"],
          "Weibull scale/shape", P_WEIBULL,
          code="lifelines.WeibullFitter().fit(t, e)"),
]}


# Node graph.  Each tuple is (node_id, question, hint, options[(label, next), ...])
# `next` values reference node ids or leaf ids.
_N = []


def _q(id_: str, question: str, options, hint: str = "") -> QuestionNode:
    return QuestionNode(id=id_, question=question, options=tuple(options), hint=hint)


INFERENCE_NODES: list[QuestionNode] = [
    _q("start", "How many variables of interest?", [
        ("One", "one_variable"),
        ("Two (relationship)", "relationship"),
        ("More than two", "multivar"),
    ], "Count the response/outcome variables you are testing."),

    # --- one variable ---
    _q("one_variable", "Is this a one-sample problem?", [
        ("Yes", "one_sample"),
        ("No (two samples)", "two_sample"),
    ]),
    _q("one_sample", "Is the underlying distribution normal, or can the central-limit theorem be assumed to hold?", [
        ("Yes", "one_normal"),
        ("No — binomial", "one_binom_leaf"),
        ("No — Poisson", "one_poisson_leaf"),
        ("No — other", "nonparam_leaf"),
    ]),
    _q("one_normal", "Is the population variance known?", [
        ("Yes", "one_z_leaf"),
        ("No", "one_t_leaf"),
    ], "Also consider the one-sample χ² test for variances (pp. 246-247)."),
    _q("one_approx", "Is the normal approximation valid?", [
        ("Yes", "normal_theory_leaf"),
        ("No", "exact_methods_leaf"),
    ]),

    # --- two samples ---
    _q("two_sample", "Are the samples independent?", [
        ("Yes", "two_independent"),
        ("No (paired/matched)", "paired_t_leaf"),
    ]),
    _q("two_independent", "Are the variances of the two samples significantly different? (F test, p. 288)", [
        ("No — variances equal", "two_t_equal_leaf"),
        ("Yes — variances unequal", "two_t_unequal_leaf"),
    ]),
    _q("two_dist", "Is the underlying distribution normal, or can the CLT be assumed to hold?", [
        ("Yes", "two_normal"),
        ("No — binomial proportions", "two_binom"),
        ("No — person-time data", "person_time_leaf"),
        ("No — other", "nonparam_leaf"),
    ]),
    _q("two_normal", "What kind of inference is needed?", [
        ("Inferences about means", "two_means"),
        ("Inferences about variances", "two_f_var_leaf"),
    ]),
    _q("two_means", "Are the samples independent?", [
        ("Yes", "two_means_indep"),
        ("No", "mcnemar_leaf"),
    ]),
    _q("two_means_indep", "Are all expected values ≥ 5?", [
        ("Yes", "chisq_indep_leaf"),
        ("No", "fisher_exact_leaf"),
    ]),
    _q("two_binom", "Are the samples independent?", [
        ("Yes", "two_binom_indep"),
        ("No", "mcnemar_leaf"),
    ]),
    _q("two_binom_indep", "Are all expected values ≥ 5?", [
        ("Yes", "chisq_indep_leaf"),
        ("No", "fisher_exact_leaf"),
    ]),

    # --- relationship between two variables ---
    _q("relationship", "What are the variable types?", [
        ("Both continuous", "both_cont"),
        ("One continuous, one categorical", "anova_entry"),
        ("Both categorical", "both_cat"),
        ("Both ordinal", "rank_corr_leaf"),
    ]),
    _q("both_cont", "What is the goal?", [
        ("Predict one variable from another", "simple_lin_leaf"),
        ("Study correlation", "corr_choice"),
        ("Time of events is important", "survival_entry"),
    ]),
    _q("corr_choice", "Are both variables normally distributed?", [
        ("Yes", "pearson_leaf"),
        ("No", "rank_corr_leaf"),
    ]),
    _q("anova_entry", "Is the outcome variable normal (or CLT)?", [
        ("Yes", "anova_normal"),
        ("No", "kruskal_wallis_leaf"),
    ]),
    _q("anova_normal", "How many ways can the categorical variable be classified?", [
        ("1", "anova_1way_leaf"),
        ("2", "anova_2way_leaf"),
        ("More than 2", "anova_higher_leaf"),
    ]),
    _q("anova_cov", "Are there covariates to be controlled for?", [
        ("No", "anova_1way_leaf"),
        ("Yes", "ancova_1way_leaf"),
    ]),
    _q("both_cat", "Are you interested in association or reproducibility?", [
        ("Association", "cat_assoc"),
        ("Reproducibility", "kappa_leaf"),
    ]),
    _q("cat_assoc", "What is the contingency-table structure?", [
        ("2×2 table", "chisq_2x2"),
        ("2×k table (ordered exposure)", "chisq_2k"),
        ("R×C table (R>2, C>2)", "chisq_rc_leaf"),
    ]),

    # --- more than two variables ---
    _q("multivar", "Is the outcome variable continuous or binary?", [
        ("Continuous", "mult_regr_leaf"),
        ("Binary", "logistic_leaf"),
    ]),

    # --- survival / incidence ---
    _q("survival_entry", "Is this a one-sample or two-sample problem?", [
        ("One-sample", "one_incidence_leaf"),
        ("Two-sample", "incidence_two"),
    ]),
    _q("incidence_two", "Do incidence rates remain constant over time?", [
        ("Yes", "incidence_compare"),
        ("No", "survival_curves"),
    ]),
    _q("incidence_compare", "What is the comparison structure?", [
        ("Two exposure groups", "two_incidence_leaf"),
        ("Trend over more than two exposure groups", "incidence_trend_leaf"),
    ]),
    _q("survival_curves", "What is the question?", [
        ("Compare survival curves of two groups (limited covariate control)", "logrank_leaf"),
        ("Effects of several risk factors on survival", "survival_factors"),
    ]),
    _q("survival_factors", "Are you willing to assume the survival curve follows a Weibull distribution?", [
        ("Yes", "weibull_leaf"),
        ("No", "cox_leaf"),
    ]),

    _q("chisq_2x2", "Are all expected values ≥ 5?", [
        ("Yes", "chisq_indep_leaf"),
        ("No", "fisher_exact_leaf"),
    ]),
    _q("chisq_2k", "Is confounding present?", [
        ("No", "chisq_trend_leaf"),
        ("Yes", "chisq_trend_mh_leaf"),
    ]),
]

# Extra leaf aliases used above
LEAVES["one_binom_leaf"] = LEAVES["one_binom"]
LEAVES["one_poisson_leaf"] = LEAVES["one_poisson"]
LEAVES["nonparam_leaf"] = LEAVES["nonparam_general"]
LEAVES["normal_theory_leaf"] = LEAVES["normal_theory"]
LEAVES["exact_methods_leaf"] = LEAVES["exact_methods"]
LEAVES["chisq_trend_mh_leaf"] = _leaf(
    "chisq_trend_mh", "Mantel-Haenszel test (trend with confounding)",
    "categorical", "statsmodels / Mantel extension",
    ["Confounding present — adjust by stratification"],
    "Mantel-Haenszel odds ratio", P_CHISQ_TREND,
    code="mantel_haenszel  # stratified 2×2 tables")

INFERENCE_TREE: dict[str, Any] = {
    "name": "Methods of Statistical Inference",
    "source": "METHODS OF STATISTICAL INFERENCE.pdf (reference decision tree; "
              "page numbers follow the BMJ 'Statistics at Square One' style)",
    "start": "start",
    "nodes": {n.id: n for n in INFERENCE_NODES},
    "leaves": LEAVES,
}

# Auto-resolve ``*_leaf`` targets that point at a leaf by its base id
for _t in (INFERENCE_TREE,):
    for _n in _t["nodes"].values():
        for _label, _target in _n.options:
            if _target.endswith("_leaf") and _target not in _t["leaves"]:
                _base = _target[:-5]
                if _base in _t["leaves"]:
                    _t["leaves"][_target] = _t["leaves"][_base]
                elif _target != "_leaf":
                    raise KeyError(f"unresolved leaf target: {_target}")


# ---------------------------------------------------------------------------
# The Beloit College univariate tree (source PNG)
# ---------------------------------------------------------------------------

UNIVARIATE_LEAVES: dict[str, TestLeaf] = {l.id: l for l in [
    _leaf("gof", "χ² goodness-of-fit test", "categorical", "scipy.stats.chisquare",
          ["One categorical variable", "Expected counts from theory", "Expected ≥ 5 per cell"],
          "Cramér's V / ω", "Grosofsky tree: nominal → 1 variable → observed vs expected",
          code="scipy.stats.chisquare(observed, f_exp=expected)"),
    _leaf("ztest", "z-test (single sample)", "one-sample", "scipy.stats.norm",
          ["Interval/ratio data", "Variance known", "Normal distribution"],
          "Cohen's d", "Grosofsky tree: interval/ratio → 1 variable → variance known",
          code="z = (xbar - mu0)/(sigma/sqrt(n))"),
    _leaf("ttest1", "Student's t-test (single sample)", "one-sample", "scipy.stats.ttest_1samp",
          ["Interval/ratio data", "Variance unknown"],
          "Cohen's d", "Grosofsky tree: interval/ratio → 1 variable → variance unknown",
          code="scipy.stats.ttest_1samp(x, popmean=mu0)"),
    _leaf("chisq_ind", "χ² test of independence", "categorical", "scipy.stats.chi2_contingency",
          ["Two nominal variables", "Independent observations", "Expected ≥ 5 per cell"],
          "Cramér's V", "Grosofsky tree: nominal → relationship between 2 variables",
          code="scipy.stats.chi2_contingency(table)"),
    _leaf("ind_t", "Independent-samples t-test", "two-sample", "scipy.stats.ttest_ind",
          ["Interval/ratio DV", "2 levels (between subjects)", "Normality", "Homogeneity of variance (or Welch)"],
          "Cohen's d", "Grosofsky tree: interval/ratio → 2 levels → between subjects",
          code="scipy.stats.ttest_ind(g1, g2)"),
    _leaf("dep_t", "Dependent-samples t-test (paired)", "two-sample", "scipy.stats.ttest_rel",
          ["Interval/ratio DV", "2 levels (within subjects)", "Normality of differences"],
          "Cohen's d (paired)", "Grosofsky tree: interval/ratio → 2 levels → within subjects",
          code="scipy.stats.ttest_rel(before, after)"),
    _leaf("mw", "Mann-Whitney U test", "two-sample", "scipy.stats.mannwhitneyu",
          ["Ordinal/continuous DV", "2 independent groups", "Non-normal"],
          "Rank-biserial r", "Grosofsky tree: ordinal → 2 groups → between subjects",
          code="scipy.stats.mannwhitneyu(g1, g2)"),
    _leaf("wilcoxon", "Wilcoxon signed-rank test", "two-sample", "scipy.stats.wilcoxon",
          ["Ordinal/continuous DV", "2 dependent groups", "Non-normal differences"],
          "Rank-biserial r", "Grosofsky tree: ordinal → 2 groups → within subjects",
          code="scipy.stats.wilcoxon(before, after)"),
    _leaf("sign", "Sign test (quick but not very accurate)", "two-sample",
          "scipy.stats.binomtest",
          ["Ordinal/paired data", "Non-normal", "Quick check"],
          "—", "Grosofsky tree: ordinal → within subjects → quick alternative",
          code="scipy.stats.binomtest(k_pos, n_pairs, p=0.5)"),
    _leaf("bw_anova", "One-way between-subjects ANOVA", "k-sample", "scipy.stats.f_oneway",
          ["Interval/ratio DV", "3+ groups between subjects", "Normality", "Homogeneity of variance"],
          "η²", "Grosofsky tree: interval/ratio → 3+ levels → between subjects",
          code="scipy.stats.f_oneway(*groups)"),
    _leaf("ws_anova", "One-way within-subjects ANOVA (repeated measures)", "k-sample",
          "statsmodels AnovaRM",
          ["Interval/ratio DV", "3+ levels within subjects", "Sphericity"],
          "Partial η²", "Grosofsky tree: interval/ratio → 3+ levels → within subjects",
          code="statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['time']).fit()"),
    _leaf("kw", "Kruskal-Wallis test", "k-sample", "scipy.stats.kruskal",
          ["Ordinal/continuous DV", "3+ independent groups", "Non-normal"],
          "ε²", "Grosofsky tree: ordinal → 3+ groups → between subjects",
          code="scipy.stats.kruskal(*groups)"),
    _leaf("friedman", "Friedman test", "k-sample", "scipy.stats.friedmanchisquare",
          ["Ordinal/continuous DV", "3+ related groups", "Non-normal"],
          "Kendall's W", "Grosofsky tree: ordinal → 3+ groups → within subjects",
          code="scipy.stats.friedmanchisquare(*related_groups)"),
    _leaf("two_bw_anova", "2-way (or higher) between-subjects ANOVA", "k-sample",
          "statsmodels ols + anova_lm",
          ["Two+ between-subjects factors", "Normality", "Homogeneity of variance"],
          "Partial η²", "Grosofsky tree: ≥2 IVs → all between subjects",
          code="smf.ols('y ~ C(a) * C(b)', data).fit()"),
    _leaf("two_ws_anova", "2-way (or higher) within-subjects ANOVA", "k-sample",
          "statsmodels AnovaRM",
          ["Two+ within-subjects factors", "Sphericity"],
          "Partial η²", "Grosofsky tree: ≥2 IVs → all within subjects",
          code="statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['a','b']).fit()"),
    _leaf("mixed_anova", "Mixed ANOVA (between + within factors)", "k-sample",
          "statsmodels / pingouin.mixed_anova",
          ["At least one between- and one within-subjects factor", "Normality", "Sphericity for within factors"],
          "Partial η²", "Grosofsky tree: ≥2 IVs → mixed design",
          code="pingouin.mixed_anova(data, dv='y', within='time', between='group', subject='id')"),
    _leaf("pearson", "Pearson correlation", "association", "scipy.stats.pearsonr",
          ["Both variables continuous and bivariate normal", "Linear relationship"],
          "r (with 95% CI)", "Grosofsky tree: both interval/ratio, normal",
          code="scipy.stats.pearsonr(x, y)"),
    _leaf("rank_corr", "Rank correlation (Spearman)", "association", "scipy.stats.spearmanr",
          ["Ordinal or non-normal variables", "Monotonic relationship"],
          "ρ (rho)", "Grosofsky tree: ordinal / non-normal variables",
          code="scipy.stats.spearmanr(x, y)"),
]}


UNIVARIATE_NODES: list[QuestionNode] = [
    _q("start", "How many variables?", [
        ("1 variable", "one_var"),
        ("Relationship between 2 variables", "two_var_rel"),
    ], "This tree covers univariate techniques; multiple DVs need special techniques (e.g. MANOVA)."),
    _q("one_var", "What is the measurement scale?", [
        ("Nominal (categorical)", "gof_leaf"),
        ("Ordinal", "one_ordinal"),
        ("Interval / ratio", "one_interval"),
    ]),
    _q("one_ordinal", "What is the question?", [
        ("Observed vs expected distribution", "gof_leaf"),
        ("Test a single value (nonparametric)", "sign_leaf"),
    ]),
    _q("one_interval", "Is the population variance known?", [
        ("Yes", "ztest_leaf"),
        ("No", "ttest1_leaf"),
    ]),
    _q("two_var_rel", "What are the variable types?", [
        ("Both nominal", "chisq_ind_leaf"),
        ("Both ordinal", "rank_corr_leaf"),
        ("One nominal, one interval/ratio", "group_compare"),
        ("Both interval/ratio", "corr_choice_uni"),
    ]),
    _q("group_compare", "How many levels of the categorical variable?", [
        ("2 levels", "two_levels"),
        ("3 or more levels", "three_levels"),
    ]),
    _q("two_levels", "Are the groups independent (between subjects) or related (within subjects)?", [
        ("Between subjects (independent)", "two_between"),
        ("Within subjects (dependent)", "two_within"),
    ]),
    _q("two_between", "Is the outcome interval/ratio and normal?", [
        ("Yes", "ind_t_leaf"),
        ("No (ordinal/non-normal)", "mw_leaf"),
    ]),
    _q("two_within", "Is the outcome interval/ratio and normal?", [
        ("Yes", "dep_t_leaf"),
        ("No (ordinal/non-normal)", "wilcoxon_leaf"),
    ]),
    _q("three_levels", "Are the groups between or within subjects?", [
        ("Between subjects", "three_between"),
        ("Within subjects", "three_within"),
    ]),
    _q("three_between", "Is the outcome interval/ratio and normal?", [
        ("Yes", "bw_anova_leaf"),
        ("No (ordinal/non-normal)", "kw_leaf"),
    ]),
    _q("three_within", "Is the outcome interval/ratio and normal?", [
        ("Yes", "ws_anova_leaf"),
        ("No (ordinal/non-normal)", "friedman_leaf"),
    ]),
    _q("corr_choice_uni", "Both interval/ratio — are both normally distributed?", [
        ("Yes", "pearson_leaf"),
        ("No", "rank_corr_leaf"),
    ]),
    _q("multi_iv", "How are the independent variables arranged?", [
        ("All between subjects", "two_bw_anova_leaf"),
        ("All within subjects", "two_ws_anova_leaf"),
        ("Mixed (at least one of each)", "mixed_anova_leaf"),
    ], "≥2 independent variables (2-way or higher ANOVA)."),
]

# aliases so univariate leaves resolve
for _alias, _target in [("gof_leaf", "gof"), ("ztest_leaf", "ztest"),
                        ("ttest1_leaf", "ttest1"), ("chisq_ind_leaf", "chisq_ind"),
                        ("ind_t_leaf", "ind_t"), ("dep_t_leaf", "dep_t"),
                        ("mw_leaf", "mw"), ("wilcoxon_leaf", "wilcoxon"),
                        ("sign_leaf", "sign"), ("bw_anova_leaf", "bw_anova"),
                        ("ws_anova_leaf", "ws_anova"), ("kw_leaf", "kw"),
                        ("friedman_leaf", "friedman"), ("two_bw_anova_leaf", "two_bw_anova"),
                        ("two_ws_anova_leaf", "two_ws_anova"), ("mixed_anova_leaf", "mixed_anova"),
                        ("pearson_leaf", "pearson"), ("rank_corr_leaf", "rank_corr")]:
    UNIVARIATE_LEAVES[_alias] = UNIVARIATE_LEAVES[_target]

UNIVARIATE_TREE: dict[str, Any] = {
    "name": "Decision Tree: Inferential Statistics (univariate)",
    "source": "statistical-tests-decision-tree.png — Alexis Grosofsky, Ph.D., "
              "Beloit College (revised 1/09)",
    "start": "start",
    "nodes": {n.id: n for n in UNIVARIATE_NODES},
    "leaves": UNIVARIATE_LEAVES,
}


# ---------------------------------------------------------------------------
# Walker + convenience API
# ---------------------------------------------------------------------------

def walk(tree: dict[str, Any], answers: dict[str, str]) -> list[dict[str, Any]]:
    """Walk a tree with ``answers`` = {node_id: chosen option label}.

    Returns the list of visited steps, ending with the resolved leaf
    (a :class:`TestLeaf` converted to dict) or the node where the walk stops
    because no answer / option matched.
    """
    steps: list[dict[str, Any]] = []
    node_id = tree["start"]
    nodes, leaves = tree["nodes"], tree["leaves"]

    while node_id in nodes:
        node = nodes[node_id]
        steps.append(node.to_dict())
        answer = answers.get(node_id)
        if answer is None:
            steps.append({"stopped": True, "node": node_id, "reason": "no answer"})
            return steps
        nxt = None
        for label, target in node.options:
            if str(label).strip().lower() == str(answer).strip().lower():
                nxt = target
                break
        if nxt is None:
            steps.append({"stopped": True, "node": node_id, "reason": f"unknown answer: {answer!r}"})
            return steps
        node_id = nxt

    if node_id in leaves:
        steps.append(leaves[node_id].to_dict())
    else:
        steps.append({"stopped": True, "node": node_id, "reason": "unknown target"})
    return steps


def recommend_inference(
    *,
    n_variables: str = "one",
    one_sample: Optional[bool] = None,
    normality: Optional[bool] = None,
    distribution: str = "normal",          # normal | binomial | poisson | other
    variance_known: Optional[bool] = None,
    samples_independent: Optional[bool] = None,
    variances_equal: Optional[bool] = None,
    outcome_type: Optional[str] = None,    # continuous | categorical | ordinal | binary
    variable_types: Optional[str] = None,  # both_continuous | one_cont_one_cat | both_categorical | both_ordinal
    goal: Optional[str] = None,            # predict | correlation | time_to_event
    n_categories: Optional[int] = None,
    covariates: bool = False,
    association: Optional[str] = None,     # association | reproducibility
    categorical_table: Optional[str] = None,  # "2x2" | "2xk" | "R x C"
    expected_ge_5: Optional[bool] = None,
    confounding: bool = False,
    survival: Optional[str] = None,        # compare_two | risk_factors | trend
    rates_constant: Optional[bool] = None,
    weibull: Optional[bool] = None,
    n_levels: int = 2,             # univariate tree: levels of the categorical variable
    tree: str = "inference",
) -> dict[str, Any]:
    """Recommend a statistical test from the reference decision trees.

    Parameters mirror the questions in the trees. Returns the final
    recommendation dict (``TestLeaf.to_dict()``) plus the walked path.
    """
    if tree == "univariate":
        return _recommend_univariate(
            n_variables=n_variables, variable_types=variable_types,
            normality=normality, variance_known=variance_known,
            samples_independent=samples_independent, outcome_type=outcome_type,
            n_levels=n_levels,
        )

    answers: dict[str, str] = {}
    if n_variables == "two":
        answers["start"] = "Two (relationship)"
        if variable_types == "both_continuous":
            answers["relationship"] = "Both continuous"
            if goal == "predict":
                answers["both_cont"] = "Predict one variable from another"
            elif goal == "time_to_event":
                answers["both_cont"] = "Time of events is important"
            else:
                answers["both_cont"] = "Study correlation"
                answers["corr_choice"] = "Yes" if normality else "No"
        elif variable_types == "one_cont_one_cat":
            answers["relationship"] = "One continuous, one categorical"
            answers["anova_entry"] = "Yes" if normality else "No"
            if normality:
                if n_categories == 1:
                    answers["anova_normal"] = "1"
                elif n_categories == 2:
                    answers["anova_normal"] = "2"
                else:
                    answers["anova_normal"] = "More than 2"
        elif variable_types == "both_categorical":
            answers["relationship"] = "Both categorical"
            if association == "association":
                answers["both_cat"] = "Association"
                table = categorical_table or "R x C"
                answers["cat_assoc"] = {
                    "2x2": "2×2 table", "2xk": "2×k table (ordered exposure)",
                    "R x C": "R×C table (R>2, C>2)",
                }.get(table, "R×C table (R>2, C>2)")
                if table == "2x2":
                    answers["chisq_2x2"] = "Yes" if expected_ge_5 else "No"
                elif table == "2xk":
                    answers["chisq_2k"] = "Yes" if confounding else "No"
            else:
                answers["both_cat"] = "Reproducibility"
        elif variable_types == "both_ordinal":
            answers["relationship"] = "Both ordinal"
    elif n_variables == "more":
        answers["start"] = "More than two"
        answers["multivar"] = "Binary" if outcome_type == "binary" else "Continuous"
    else:
        answers["start"] = "One"
        if one_sample is True:
            answers["one_variable"] = "Yes"
            if distribution == "binomial":
                answers["one_sample"] = "No — binomial"
            elif distribution == "poisson":
                answers["one_sample"] = "No — Poisson"
            elif normality is False:
                answers["one_sample"] = "No — other"
            else:
                answers["one_sample"] = "Yes"
                answers["one_normal"] = "Yes" if variance_known else "No"
        else:
            answers["one_variable"] = "No (two samples)"
            if samples_independent is False:
                answers["two_sample"] = "No (paired/matched)"
            else:
                answers["two_sample"] = "Yes"
                if variances_equal is False:
                    answers["two_independent"] = "Yes — variances unequal"
                elif variances_equal is True:
                    answers["two_independent"] = "No — variances equal"
                else:
                    if distribution in ("binomial",):
                        answers["two_dist"] = "No — binomial proportions"
                    elif distribution in ("poisson", "other"):
                        answers["two_dist"] = "No — other"
                    else:
                        answers["two_dist"] = "Yes"
                        answers["two_normal"] = "Inferences about means"

    if survival and n_variables in ("two", "one"):
        answers["start"] = "Two (relationship)"
        answers["relationship"] = "Both continuous"
        answers["both_cont"] = "Time of events is important"
        answers["survival_entry"] = "Two-sample" if survival != "one_sample" else "One-sample"
        if survival == "compare_two":
            answers["incidence_two"] = "No"
            answers["survival_curves"] = "Compare survival curves of two groups (limited covariate control)"
        elif survival == "risk_factors":
            answers["incidence_two"] = "No"
            answers["survival_curves"] = "Effects of several risk factors on survival"
            answers["survival_factors"] = "No" if weibull is False else "Yes"
        elif survival == "trend":
            answers["incidence_two"] = "Yes"
            answers["incidence_compare"] = "Trend over more than two exposure groups"

    steps = walk(INFERENCE_TREE if tree == "inference" else UNIVARIATE_TREE, answers)
    final = steps[-1]
    return {"tree": tree, "steps": steps, "recommendation": final}


def _recommend_univariate(*, n_variables, variable_types, normality,
                          variance_known, samples_independent, outcome_type,
                          n_levels=2) -> dict[str, Any]:
    answers: dict[str, str] = {}
    if n_variables == "two":
        answers["start"] = "Relationship between 2 variables"
        if variable_types == "both_nominal":
            answers["two_var_rel"] = "Both nominal"
        elif variable_types == "both_ordinal":
            answers["two_var_rel"] = "Both ordinal"
        elif variable_types == "one_nom_one_int":
            answers["two_var_rel"] = "One nominal, one interval/ratio"
            if n_levels <= 2:
                answers["group_compare"] = "2 levels"
                if samples_independent is False:
                    answers["two_levels"] = "Within subjects (dependent)"
                    answers["two_within"] = "Yes" if normality else "No (ordinal/non-normal)"
                else:
                    answers["two_levels"] = "Between subjects (independent)"
                    answers["two_between"] = "Yes" if normality else "No (ordinal/non-normal)"
            else:
                answers["group_compare"] = "3 or more levels"
                if samples_independent is False:
                    answers["three_levels"] = "Within subjects"
                    answers["three_within"] = "Yes" if normality else "No (ordinal/non-normal)"
                else:
                    answers["three_levels"] = "Between subjects"
                    answers["three_between"] = "Yes" if normality else "No (ordinal/non-normal)"
        else:
            answers["two_var_rel"] = "Both interval/ratio"
            answers["corr_choice_uni"] = "Yes" if normality else "No"
    else:
        answers["start"] = "1 variable"
        if variable_types == "nominal":
            answers["one_var"] = "Nominal (categorical)"
        elif variable_types == "ordinal":
            answers["one_var"] = "Ordinal"
            answers["one_ordinal"] = "Test a single value (nonparametric)"
        else:
            answers["one_var"] = "Interval / ratio"
            answers["one_interval"] = "Yes" if variance_known else "No"
    steps = walk(UNIVARIATE_TREE, answers)
    return {"tree": "univariate", "steps": steps, "recommendation": steps[-1]}


def describe_test(test_id: str, tree: str = "inference") -> dict[str, Any]:
    """Return the metadata dict for a test id (leaf)."""
    leaves = INFERENCE_TREE["leaves"] if tree == "inference" else UNIVARIATE_TREE["leaves"]
    if test_id in leaves:
        return leaves[test_id].to_dict()
    raise KeyError(f"unknown test id: {test_id!r}")


def tree_to_dict(tree: str = "inference") -> dict[str, Any]:
    """Serialise a tree to plain JSON-safe dicts (for the web chooser)."""
    t = INFERENCE_TREE if tree == "inference" else UNIVARIATE_TREE
    return {
        "name": t["name"], "source": t["source"], "start": t["start"],
        "nodes": {k: v.to_dict() for k, v in t["nodes"].items()},
        "leaves": {k: v.to_dict() for k, v in t["leaves"].items()},
    }
