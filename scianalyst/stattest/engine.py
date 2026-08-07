"""Module 4 — Statistical Decision Engine.

Deterministic routing (§38) with modular sub-engines (§6-16). The engine
never starts from "is the data normal?" — the scientific question, design,
experimental unit, outcome type and dependence structure come first (§42).
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Optional

from .design import (
    StatisticalDesign,
    GOAL_ESTIMATE, GOAL_ONE_SAMPLE, GOAL_TWO_GROUPS, GOAL_MULTI_GROUPS,
    GOAL_PAIRED, GOAL_REPEATED, GOAL_ASSOCIATION, GOAL_PREDICT_CONTINUOUS,
    GOAL_PREDICT_BINARY, GOAL_PREDICT_ORDINAL, GOAL_PREDICT_COUNT,
    GOAL_CATEGORICAL_ASSOC, GOAL_PROPORTIONS, GOAL_INCIDENCE, GOAL_SURVIVAL,
    GOAL_AGREEMENT, GOAL_MULTIVARIATE, GOAL_HIERARCHICAL, GOAL_LONGITUDINAL,
    GOAL_MULTIPLE_TESTS,
    CONTINUOUS, COUNT, BINARY, NOMINAL, ORDINAL, PROPORTION, RATE,
    TIME_TO_EVENT,
)
from .registry import get_test
from .guards import run_guardrails


# ---------------------------------------------------------------------------
# Recommendation object (§39 machine-readable + reportable)
# ---------------------------------------------------------------------------

@dataclass
class AnalysisRecommendation:
    analysis_family: str
    primary_test: str
    paired: bool
    alternative_test: Optional[str] = None
    effect_size: Optional[str] = None
    effect_size_label: Optional[str] = None
    confidence_interval: float = 0.95
    assumptions: list[str] = field(default_factory=list)
    diagnostics_plan: list[str] = field(default_factory=list)
    posthoc: Optional[str] = None
    multiple_testing: Optional[str] = None
    visualization: list[str] = field(default_factory=list)
    null_hypothesis: str = ""
    alternative_hypothesis: str = ""
    why: str = ""
    methods_sentence: str = ""
    code_python: str = ""
    code_r: str = ""
    warnings: list[str] = field(default_factory=list)
    confidence: str = "MODERATE"          # HIGH | MODERATE | LOW
    reasons: list[str] = field(default_factory=list)   # provenance/explanation
    interpretation: str = ""
    design_summary: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["confidence"] = self.confidence
        return d


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _warn_guardrails(design: StatisticalDesign) -> list[str]:
    return run_guardrails(design)


def _confidence(design: StatisticalDesign) -> tuple[str, list[str]]:
    missing = design.missing_essentials()
    if not missing:
        return "HIGH", []
    if len(missing) <= 1:
        return "MODERATE", [f"Missing: {missing[0]}."]
    return "LOW", [f"Missing essential information: {', '.join(missing)}."]


def _normality_note(design: StatisticalDesign) -> str:
    """§17 guardrail — never a Shapiro binary gate."""
    n = design.sample_size_total
    if n and n > 100:
        return ("With large n, formal normality tests can reject negligible "
                "deviations; assess residuals/practical deviation instead of "
                "switching tests on a Shapiro p-value.")
    if n and n < 10:
        return ("Very small n gives low-power normality tests; rely on design, "
                "estimand and plots, not a p-value gate.")
    return ("Assess normality of residuals (or paired differences) via Q-Q plots "
            "and skewness/outliers, not via a Shapiro-Wilk gate.")


# ---------------------------------------------------------------------------
# Sub-engines
# ---------------------------------------------------------------------------

def survival_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    meta = get_test("cox")
    if d.number_of_predictors == 1 and d.predictor_type in ("categorical", None):
        primary = "log_rank" if d.number_of_groups in (None, 2) or d.number_of_groups == 2 else "log_rank"
    else:
        primary = "cox"
    alt = "cox" if primary == "log_rank" else "restricted_mean_survival_time"
    rec = AnalysisRecommendation(
        analysis_family="survival",
        primary_test=primary,
        paired=False,
        alternative_test=alt,
        effect_size="hazard_ratio",
        effect_size_label="Hazard ratio (HR)",
        assumptions=["time + event indicator available",
                     "independent (non-informative) censoring",
                     "proportional hazards for Cox (check Schoenfeld residuals)"],
        diagnostics_plan=["Kaplan-Meier curves + number-at-risk table",
                          "log-minus-log plots or Schoenfeld residual test for PH",
                          "median survival when estimable"],
        visualization=["kaplan_meier", "number_at_risk", "forest_hazard"],
        null_hypothesis=d.null_hypothesis or "Survival distributions are equal (HR = 1).",
        alternative_hypothesis=d.alternative_hypothesis or "Survival distributions differ (HR ≠ 1).",
        why="Censored survival times must never be analyzed with ordinary t-tests; "
            "survival methods use the time-to-event and censoring indicators.",
        methods_sentence="Survival distributions were compared using the log-rank test "
                         "and hazard ratios estimated with Cox proportional-hazards "
                         "regression, with 95% confidence intervals.",
        code_python=("from lifelines import KaplanMeierFitter, CoxPHFitter\n"
                     "kmf = KaplanMeierFitter().fit(t, event_observed=e)\n"
                     "cph = CoxPHFitter().fit(df, duration_col='t', event_col='e')"),
        code_r=("library(survival)\n"
                "fit <- survfit(Surv(t, e) ~ group, data = df)\n"
                "cox <- coxph(Surv(t, e) ~ predictors, data = df)"),
        interpretation="A significant log-rank test / HR ≠ 1 indicates different "
                       "survival; report HR with 95% CI and check the PH assumption.",
    )
    if primary == "log_rank":
        rec.code_python = ("from lifelines.statistics import logrank_test\n"
                           "res = logrank_test(t_a, t_b, e_a, e_b)\nres.p_value")
        rec.code_r = "survdiff(Surv(t, e) ~ group, data = df)"
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def rate_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    if d.number_of_groups in (None, 1):
        primary, alt = "poisson_rate", "negative_binomial_regression"
    elif d.number_of_groups == 2:
        primary, alt = "poisson_rate", "negative_binomial_regression"
    else:
        primary, alt = "poisson_regression", "negative_binomial_regression"
    rec = AnalysisRecommendation(
        analysis_family="rate_incidence",
        primary_test=primary,
        paired=False,
        alternative_test=alt,
        effect_size="incidence_rate_ratio",
        effect_size_label="Incidence rate ratio (IRR)",
        assumptions=["event counts over exposure/person-time",
                     "Poisson process (constant rate for simple comparisons)",
                     "check overdispersion and zero-inflation"],
        diagnostics_plan=["mean-variance relationship", "overdispersion (deviance/df or NB vs Poisson)",
                          "exposure time recorded for every unit"],
        visualization=["rate_plot", "forest_rate"],
        null_hypothesis=d.null_hypothesis or "Incidence rates are equal (IRR = 1).",
        alternative_hypothesis=d.alternative_hypothesis or "Incidence rates differ (IRR ≠ 1).",
        why="Events over person-time require rate (Poisson-based) methods; "
            "ordinary t-tests ignore exposure time and overdispersion.",
        methods_sentence="Incidence rates were compared using Poisson-based rate "
                         "methods; rate ratios are reported with 95% confidence "
                         "intervals. Overdispersion was checked and a negative-binomial "
                         "model used when indicated.",
        code_python=("import statsmodels.api as sm\n"
                     "model = sm.GLM(y, X, family=sm.families.Poisson(), "
                     "offset=np.log(exposure)).fit()\n"
                     "model.summary()"),
        code_r=("glm(events ~ group + offset(log(person_time)), "
                "family = poisson, data = df)"),
        interpretation="IRR with 95% CI; IRR = 1 means no rate difference.",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def mixed_model_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    meta = get_test("linear_mixed_model")
    if d.outcome_type == BINARY:
        primary = "glmm"
        alt = "gee"
    elif d.outcome_type in (COUNT, RATE):
        primary = "glmm"
        alt = "gee"
    else:
        primary = "linear_mixed_model"
        alt = "repeated_measures_anova" if d.repeated_measures else "gee"
    rec = AnalysisRecommendation(
        analysis_family="mixed_model",
        primary_test=primary,
        paired=True,
        alternative_test=alt,
        effect_size="fixed_effect_betas" if primary == "linear_mixed_model" else "fixed_effect_estimates",
        effect_size_label="Fixed-effect estimate with 95% CI",
        assumptions=["random-effect structure reflects the design",
                     "residuals (conditional) approximately normal for LMM",
                     "independence of random effects given the model"],
        diagnostics_plan=["residual Q-Q + residual-vs-fitted",
                          "random-effect variance estimates (singular fits?)",
                          "convergence checks; compare models by AIC/REML"],
        visualization=["spaghetti_plot", "predicted_trajectories"],
        null_hypothesis=d.null_hypothesis or "No fixed effect of the predictor.",
        alternative_hypothesis=d.alternative_hypothesis or "There is a fixed effect.",
        why="Repeated measurements / hierarchical observations violate independence; "
            "mixed models model the dependence explicitly and the experimental "
            "unit (not raw measurements) determines the inferential sample size.",
        methods_sentence="Data were analyzed with linear mixed-effects models "
                         "including random intercepts for the experimental unit; "
                         "fixed effects are reported with 95% confidence intervals.",
        code_python=("import statsmodels.api as sm\n"
                     "md = smf.mixedlm('y ~ x', data=df, groups=df['subject']).fit()\n"
                     "md.summary()"),
        code_r=("library(lme4)\n"
                "fit <- lmer(y ~ x + (1 | subject), data = df)\n"
                "summary(fit)"),
        interpretation="Interpret the fixed-effect estimate and its CI; the random "
                       "structure accounts for within-unit correlation.",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def one_sample_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    ot = d.outcome_type
    if d.inferential_goal == GOAL_ESTIMATE:
        rec = AnalysisRecommendation(
            analysis_family="estimation",
            primary_test="bootstrap_ci" if ot not in (CONTINUOUS,) else "estimation_ci",
            paired=False,
            effect_size="point_estimate",
            effect_size_label="Point estimate (mean/median/proportion)",
            assumptions=["representative sample"],
            diagnostics_plan=["descriptive statistics", "histogram/KDE", "missingness"],
            visualization=["histogram_kde", "estimation_plot"],
            null_hypothesis=d.null_hypothesis or "No hypothesis tested (estimation objective).",
            alternative_hypothesis=d.alternative_hypothesis or "—",
            why="The goal is to estimate a population quantity with an interval, "
                "not to test a hypothesis.",
            methods_sentence="The population quantity was estimated with its 95% "
                             "confidence interval.",
            interpretation="Report the estimate with CI; do not dichotomize by significance.",
        )
        rec.warnings = _warn_guardrails(d)
        rec.confidence, rec.reasons = _confidence(d)
        return rec

    if ot == BINARY:
        primary, alt, es = "binomial_test", "wilson_ci", "proportion_difference"
        viz = ["proportion_plot", "binom_ci_plot"]
        methods = ("The proportion was compared with the reference value using an "
                   "exact binomial test; the observed proportion and its Wilson "
                   "95% confidence interval are reported.")
        py = ("from scipy.stats import binomtest\n"
              "binomtest(k, n, p=p0)")
        r = "binom.test(k, n, p = p0)"
    elif ot == COUNT:
        primary, alt, es = "poisson_rate", "negative_binomial_regression", "rate_ratio"
        viz = ["rate_plot"]
        methods = ("Counts were modeled with a one-sample Poisson test/rate "
                   "inference, checking overdispersion.")
        py = ("from scipy.stats import poisson\n"
              "# exact Poisson interval / test against lambda0")
        r = "poisson.test(x, T = exposure, r = rate0)"
    else:  # continuous / ordinal
        if d.outcome_type == ORDINAL or d.distribution_family in ("skewed", "heavy_tailed"):
            primary, alt = "wilcoxon_signed_rank", "sign_test"
            es = "paired_rank_biserial"
            methods = ("The sample was compared with the reference value using a "
                       "Wilcoxon signed-rank test on deviations from the reference.")
            py = "scipy.stats.wilcoxon(x - mu0)"
            r = "wilcox.test(x, mu = mu0)"
        else:
            if d.distribution_family == "known_variance":
                primary, alt = "one_sample_z", "one_sample_t"
            else:
                primary, alt = "one_sample_t", "wilcoxon_signed_rank"
            es = "cohens_dz"
            methods = ("The population mean was compared with the reference value "
                       "using a two-sided one-sample t test; the mean difference and "
                       "its 95% confidence interval are reported.")
            py = "scipy.stats.ttest_1samp(x, popmean=mu0)"
            r = "t.test(x, mu = mu0)"
        viz = ["histogram_kde", "qq_plot", "estimation_plot"]

    rec = AnalysisRecommendation(
        analysis_family="one_sample",
        primary_test=primary,
        paired=False,
        alternative_test=alt,
        effect_size=es,
        effect_size_label="Mean difference (Cohen's dz)" if es == "cohens_dz"
                          else "Proportion difference" if es == "proportion_difference"
                          else "Rank-biserial r" if es == "paired_rank_biserial" else "Rate ratio",
        assumptions=get_test(primary)["assumptions"],
        diagnostics_plan=[_normality_note(d), "Q-Q plot of the data (or deviations)",
                          "skewness / outliers inspection"],
        visualization=viz,
        null_hypothesis=d.null_hypothesis or "The population value equals the reference value.",
        alternative_hypothesis=d.alternative_hypothesis or "The population value differs from the reference.",
        why="One-sample problems compare the sample with a fixed reference; "
            "choice of mean-based vs rank-based method depends on the estimand "
            "and distribution, not on a normality-test gate.",
        methods_sentence=methods,
        code_python=py,
        code_r=r,
        interpretation="Significance vs the reference; always report the effect "
                       "(difference/proportion) with its CI.",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def two_group_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    paired = d.independent_or_paired in ("paired", "repeated")
    ot = d.outcome_type
    rec = AnalysisRecommendation(analysis_family="two_group_continuous",
                                primary_test="welch_t_test", paired=paired)
    rec.confidence_interval = d.confidence_level

    if ot in (BINARY, NOMINAL) and d.predictor_type != "continuous":
        if paired:
            rec.analysis_family = "two_group_paired_binary"
            rec.primary_test = "mcnemar"
            rec.alternative_test = "exact_mcnemar"
            rec.effect_size = "paired_odds_ratio"
            rec.effect_size_label = "Paired odds ratio"
            rec.assumptions = get_test("mcnemar")["assumptions"]
            rec.visualization = ["paired_proportion_plot"]
            rec.why = "Paired binary outcomes must use McNemar's test; an ordinary χ² would treat the paired observations as independent (§7.4)."
            rec.methods_sentence = ("Paired binary outcomes were compared with McNemar's test; "
                                    "the paired odds ratio is reported with a 95% confidence interval.")
            rec.code_python = ("# discordant pairs b, c\n"
                               "import scipy.stats as st\n"
                               "chi2 = (b - c)**2 / (b + c); p = st.chi2.sf(chi2, 1)")
            rec.code_r = "mcnemar.test(table)"
            rec.null_hypothesis = "The two paired proportions are equal."
            rec.alternative_hypothesis = "The paired proportions differ."
            rec.interpretation = "McNemar assesses whether discordant pairs favour one condition."
        else:
            rec.analysis_family = "two_group_binary"
            rec.primary_test = "chi_square" if d.expected_cell_counts != "sparse" else "fisher_exact"
            rec.alternative_test = "fisher_exact" if rec.primary_test == "chi_square" else "chi_square"
            rec.effect_size = "odds_ratio"
            rec.effect_size_label = "Odds ratio (OR)"
            rec.assumptions = get_test(rec.primary_test)["assumptions"]
            rec.visualization = ["mosaic_plot", "grouped_bar_proportions"]
            rec.why = ("Binary outcomes in two independent groups form a 2×2 table; "
                       "Fisher's exact test is used when expected counts are small/sparse (§7.3).")
            rec.methods_sentence = ("Proportions were compared between groups using a "
                                    "χ² test of independence (or Fisher's exact test for "
                                    "sparse tables); odds ratios are reported with 95% "
                                    "confidence intervals.")
            rec.code_python = ("from scipy.stats import chi2_contingency, fisher_exact\n"
                               "chi2_contingency(table)\n# or fisher_exact(table)")
            rec.code_r = "chisq.test(table)  # or fisher.test(table)"
            rec.null_hypothesis = "The proportions are equal across groups (OR = 1)."
            rec.alternative_hypothesis = "The proportions differ (OR ≠ 1)."
            rec.interpretation = "OR > 1 favours the outcome in the reference group; report OR + CI."
        rec.warnings = _warn_guardrails(d)
        rec.confidence, rec.reasons = _confidence(d)
        return rec

    if ot in (COUNT, RATE):
        rec.analysis_family = "two_group_rate"
        rec.primary_test = "poisson_rate"
        rec.alternative_test = "negative_binomial_regression"
        rec.effect_size = "incidence_rate_ratio"
        rec.effect_size_label = "Incidence rate ratio (IRR)"
        rec.assumptions = ["counts over exposure time", "Poisson process", "check overdispersion"]
        rec.visualization = ["rate_plot", "forest_rate"]
        rec.why = "Counts/rates need rate-based inference with exposure time."
        rec.methods_sentence = ("Event rates were compared using Poisson-based rate "
                                "inference; rate ratios are reported with 95% CIs.")
        rec.code_python = ("import statsmodels.api as sm\n"
                           "sm.GLM(y, X, family=sm.families.Poisson(), "
                           "offset=np.log(exposure)).fit()")
        rec.code_r = "glm(events ~ group + offset(log(pt)), family=poisson, data=df)"
        rec.null_hypothesis = "Rates are equal (IRR = 1)."
        rec.alternative_hypothesis = "Rates differ (IRR ≠ 1)."
        rec.interpretation = "IRR with CI; check overdispersion."
        rec.warnings = _warn_guardrails(d)
        rec.confidence, rec.reasons = _confidence(d)
        return rec

    # continuous / ordinal two groups
    if paired:
        rec.analysis_family = "two_group_paired_continuous"
        rec.primary_test = "paired_t"
        rec.alternative_test = "wilcoxon_signed_rank"
        rec.effect_size = "cohens_dz"
        rec.effect_size_label = "Cohen's dz (paired)"
        rec.assumptions = get_test("paired_t")["assumptions"]
        rec.visualization = ["paired_dot_line", "raincloud_paired"]
        rec.why = ("Paired/matched designs analyze WITHIN-PAIR differences; "
                   "independence is across pairs, not across measurements (§7.2).")
        rec.methods_sentence = ("Paired observations were compared with a two-sided "
                                "paired t test on within-pair differences; the mean "
                                "paired difference and its 95% confidence interval are "
                                "reported (Cohen's dz as effect size).")
        rec.code_python = "scipy.stats.ttest_rel(before, after)"
        rec.code_r = "t.test(before, after, paired = TRUE)"
        rec.null_hypothesis = "The mean paired difference is zero."
        rec.alternative_hypothesis = "The mean paired difference is not zero."
        rec.interpretation = "Report the paired difference with CI; check assumptions on the differences."
    else:
        rec.analysis_family = "two_group_continuous"
        rec.primary_test = "welch_t_test"          # §7.1 default; no F-test gate
        rec.alternative_test = "mann_whitney_u"
        rec.effect_size = "hedges_g"
        rec.effect_size_label = "Hedges' g (bias-corrected Cohen's d)"
        rec.assumptions = get_test("welch_t_test")["assumptions"]
        rec.visualization = ["box_strip", "violin_strip", "estimation_plot"]
        rec.why = ("Welch's t test is the default for two independent groups: it is "
                   "robust to unequal variances and unequal group sizes, and does not "
                   "require an F/Levene gate before choosing it (§7.1, §18). "
                   "Mann-Whitney is an alternative when mean-based comparison is "
                   "scientifically unsuitable — it is NOT simply 'the nonparametric "
                   "t test' and does not necessarily test equality of medians.")
        rec.methods_sentence = ("Between-group differences were assessed using two-sided "
                                "Welch's t tests, which do not assume equal variances. "
                                "Effect sizes were reported as Hedges' g with 95% "
                                "confidence intervals.")
        rec.code_python = "scipy.stats.ttest_ind(g1, g2, equal_var=False)"
        rec.code_r = "t.test(g1, g2, var.equal = FALSE)"
        rec.null_hypothesis = "The population means are equal."
        rec.alternative_hypothesis = "The population means differ."
        rec.interpretation = ("A significant result indicates the group means differ; "
                              "report Hedges' g with CI, not p alone.")

    rec.diagnostics_plan = [_normality_note(d),
                            "Q-Q plot of residuals (or paired differences)",
                            "group variances / Levene (diagnostic only, not a gate)"]
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def multigroup_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    rec = AnalysisRecommendation(analysis_family="multigroup_continuous",
                                primary_test="welch_anova", paired=False)
    ot = d.outcome_type
    paired = d.independent_or_paired in ("paired", "repeated")
    n_groups = d.number_of_groups or 3

    if ot in (BINARY, NOMINAL):
        rec.analysis_family = "multigroup_categorical"
        rec.primary_test = "chi_square" if d.expected_cell_counts != "sparse" else "monte_carlo_chi2"
        rec.alternative_test = "logistic_regression"
        rec.effect_size = "cramers_v"
        rec.effect_size_label = "Cramér's V"
        rec.assumptions = ["categorical outcome", "expected counts adequate",
                           "independent observations"]
        rec.visualization = ["mosaic_plot", "grouped_bar_proportions"]
        rec.why = "Categorical outcomes across 3+ groups form an R×C table (§11)."
        rec.methods_sentence = ("Categorical outcomes were compared across groups "
                                "using a χ² test; Cramér's V is reported as the effect size.")
        rec.code_python = "scipy.stats.chi2_contingency(table)"
        rec.code_r = "chisq.test(table)"
        rec.null_hypothesis = "The outcome distribution is independent of the group."
        rec.alternative_hypothesis = "The outcome distribution depends on the group."
        rec.interpretation = "Significant χ² → association; report Cramér's V."
    elif paired:
        rec.analysis_family = "multigroup_repeated"
        rec.primary_test = "friedman"
        rec.alternative_test = "repeated_measures_anova"
        rec.effect_size = "kendalls_w"
        rec.effect_size_label = "Kendall's W"
        rec.assumptions = ["related groups (same units)", "ordinal or continuous outcome"]
        rec.posthoc = "wilcoxon_paired_corrected"
        rec.multiple_testing = "benjamini_hochberg"
        rec.visualization = ["spaghetti_plot"]
        rec.why = "Repeated measurements across 3+ levels need within-subject methods; Friedman is the rank-based option (§8.5)."
        rec.methods_sentence = ("Repeated measurements were compared with a Friedman "
                                "test followed, where significant, by paired Wilcoxon "
                                "comparisons with Benjamini-Hochberg correction.")
        rec.code_python = "scipy.stats.friedmanchisquare(*levels)"
        rec.code_r = "friedman.test(y ~ time | id, data = df)"
        rec.null_hypothesis = "The outcome is the same at all levels."
        rec.alternative_hypothesis = "The outcome differs across levels."
        rec.interpretation = "Omnibus + corrected post-hocs; report Kendall's W."
    else:
        rec.primary_test = "welch_anova"
        rec.alternative_test = "kruskal_wallis"
        rec.effect_size = "eta_squared"
        rec.effect_size_label = "η² (omega-squared preferred)"
        rec.assumptions = ["independent groups", "continuous outcome",
                           "normality of residuals (approx.)", "variances may differ (Welch)"]
        rec.posthoc = "games_howell"
        rec.multiple_testing = "automatic_in_posthoc"
        rec.visualization = ["box_violin_strip", "grouped_means_ci"]
        rec.why = ("For 3+ independent groups the omnibus test comes first; "
                   "Welch ANOVA handles heteroscedasticity without a variance gate, "
                   "with Games-Howell post-hoc and multiplicity correction — never "
                   "three uncorrected pairwise t-tests (§8.1, §20).")
        rec.methods_sentence = ("Group differences were assessed using two-sided "
                                "Kruskal-Wallis/Welch-ANOVA tests followed, where "
                                "significant, by Games-Howell (or Dunn's) "
                                "multiple-comparison tests with Benjamini-Hochberg "
                                "correction.")
        rec.code_python = ("import pingouin as pg\n"
                           "pg.welch_anova(data, dv='y', between='group')\n"
                           "pg.pairwise_gameshowell(data, dv='y', between='group')")
        rec.code_r = ("oneway.test(y ~ group, data = df)\n"
                      "rstatix::games_howell_test(df, y ~ group)")
        rec.null_hypothesis = "All group means are equal."
        rec.alternative_hypothesis = "At least one group mean differs."
        rec.interpretation = "Omnibus p first; interpret post-hoc pairs with corrected p/q values."

    rec.diagnostics_plan = [_normality_note(d), "residual Q-Q plot", "group variance inspection"]
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def association_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    if d.outcome_type in (NOMINAL, BINARY) or d.predictor_type in ("categorical", NOMINAL, BINARY):
        # categorical association → contingency engine
        return contingency_engine(d)
    if d.outcome_type == ORDINAL or d.distribution_family in ("skewed", "heavy_tailed"):
        primary, alt, es = "spearman", "kendall", "spearman_rho"
        es_label = "Spearman's ρ"
        methods = ("Associations were quantified with Spearman's rank correlation ρ "
                   "and its 95% confidence interval.")
    else:
        primary, alt, es = "pearson", "spearman", "pearson_r"
        es_label = "Pearson's r"
        methods = ("The linear association between variables was quantified with "
                   "Pearson's correlation r and its 95% confidence interval.")
    rec = AnalysisRecommendation(
        analysis_family="association",
        primary_test=primary,
        paired=False,
        alternative_test=alt,
        effect_size=es,
        effect_size_label=es_label,
        assumptions=get_test(primary)["assumptions"],
        diagnostics_plan=["scatter plot", "outlier inspection", "linearity check"],
        visualization=["scatter_regression"],
        null_hypothesis="There is no association (ρ = 0).",
        alternative_hypothesis="There is an association (ρ ≠ 0).",
        why="Correlation measures association only; it does NOT establish causation (§29).",
        methods_sentence=methods,
        code_python=f"scipy.stats.{primary} (x, y)" if primary in ("pearson", "spearman") else "scipy.stats.kendalltau(x, y)",
        code_r=f"cor.test(x, y, method='{primary if primary != 'spearman' else 'spearman'}')",
        interpretation="Report r/ρ with CI; significant ≠ causal.",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def regression_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    ot = d.outcome_type
    if ot == BINARY:
        primary, es, es_label = "logistic_regression", "odds_ratios", "Odds ratios (OR)"
        methods = ("The outcome was modeled with logistic regression; odds ratios "
                   "with 95% confidence intervals are reported.")
        py = ("import statsmodels.api as sm\n"
              "sm.Logit(y, X).fit().summary()")
        r = "glm(y ~ x, family = binomial, data = df)"
    elif ot == ORDINAL:
        primary, es, es_label = "ordinal_regression", "cumulative_odds_ratios", "Cumulative ORs"
        methods = ("The ordinal outcome was modeled with ordinal logistic regression "
                   "(proportional odds); cumulative odds ratios with 95% CIs are reported.")
        py = "statsmodels.miscmodels.ordinal_model.OrderedModel(y, X).fit()"
        r = "MASS::polr(y ~ x, data = df)"
    elif ot in (COUNT, RATE):
        primary, es, es_label = "poisson_regression", "rate_ratios", "Rate ratios (RR)"
        methods = ("Count outcomes were modeled with Poisson regression; rate ratios "
                   "with 95% CIs are reported. Overdispersion was checked and a "
                   "negative-binomial model used when indicated.")
        py = ("sm.GLM(y, X, family=sm.families.Poisson(), "
              "offset=np.log(exposure)).fit()")
        r = "glm(y ~ x, family = poisson, data = df)"
    else:
        primary, es, es_label = "multiple_regression", "standardized_betas", "Standardized β"
        methods = ("The continuous outcome was modeled with multiple linear "
                   "regression; unstandardized (and standardized) coefficients with "
                   "95% confidence intervals are reported.")
        py = ("import statsmodels.api as sm\n"
              "sm.OLS(y, sm.add_constant(X)).fit().summary()")
        r = "lm(y ~ x1 + x2, data = df)"

    rec = AnalysisRecommendation(
        analysis_family="regression",
        primary_test=primary,
        paired=False,
        alternative_test="robust_model" if ot == CONTINUOUS else ("negative_binomial_regression" if ot == COUNT else "nonparametric_rank_approach"),
        effect_size=es,
        effect_size_label=es_label,
        assumptions=get_test(primary)["assumptions"],
        diagnostics_plan=["residual Q-Q", "residual-vs-fitted",
                          "influential observations", "multicollinearity (VIF) for multiple predictors"],
        visualization=["coefficient_forest", "residual_diagnostics"],
        null_hypothesis=d.null_hypothesis or "Predictors have no effect (β = 0 / OR = 1).",
        alternative_hypothesis=d.alternative_hypothesis or "At least one predictor has an effect.",
        why="Model family follows the outcome type (§10); covariates/confounders enter "
            "as predictors, and adjustment is explicit in the model.",
        methods_sentence=methods,
        code_python=py,
        code_r=r,
        interpretation="Report coefficients/ORs with CIs; association language unless "
                       "the design supports causal claims (§29).",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def contingency_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    if d.inferential_goal == GOAL_AGREEMENT:
        return agreement_engine(d)
    if d.number_of_groups == 2 and d.independent_or_paired == "paired":
        rec = two_group_engine(d)
        return rec
    table = d.expected_cell_counts
    if d.predictor_type == "continuous":
        rec = regression_engine(d)
        rec.why = "Categorical outcome with continuous predictor → regression model."
        return rec
    rec = AnalysisRecommendation(
        analysis_family="categorical_association",
        primary_test="fisher_exact" if table == "sparse" else "chi_square",
        paired=False,
        alternative_test="chi_square" if table == "sparse" else "fisher_exact",
        effect_size="cramers_v",
        effect_size_label="Cramér's V",
        assumptions=get_test("chi_square")["assumptions"],
        diagnostics_plan=["expected cell counts", "sparseness check", "mosaic plot"],
        visualization=["mosaic_plot", "grouped_bar_proportions"],
        null_hypothesis="The variables are independent.",
        alternative_hypothesis="The variables are associated.",
        why="Two categorical variables form a contingency table; the χ² test applies "
            "when expected counts are adequate, Fisher's exact for sparse tables (§11).",
        methods_sentence=("Categorical association was assessed with a χ² test of "
                          "independence (or Fisher's exact test for sparse tables); "
                          "Cramér's V is reported as the effect size."),
        code_python="scipy.stats.chi2_contingency(table)\n# or scipy.stats.fisher_exact(table)",
        code_r="chisq.test(table)  # or fisher.test(table)",
        interpretation="Significant χ² → association; report Cramér's V with the table.",
    )
    if d.inferential_goal == GOAL_PROPORTIONS:
        rec.primary_test = "cochran_armitage" if d.predictor_type in ("ordinal", None) and d.number_of_groups and d.number_of_groups > 2 else "chi_square"
        rec.why = "Ordered proportions → Cochran-Armitage trend test (§11.3)."
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


def agreement_engine(d: StatisticalDesign) -> AnalysisRecommendation:
    ot = d.outcome_type
    if ot == CONTINUOUS:
        primary, es, es_label = "icc", "icc", "Intraclass correlation coefficient (ICC)"
        methods = ("Agreement between continuous measurements was assessed with the "
                   "intraclass correlation coefficient (ICC) and Bland-Altman analysis; "
                   "mean bias and 95% limits of agreement are reported.")
        py = "pingouin.intraclass_corr(data, targets='id', raters='rater', ratings='y')"
        r = "irr::icc(df, model='twoway', type='agreement')"
    elif ot in (ORDINAL, NOMINAL):
        primary, es, es_label = "cohen_kappa", "cohens_kappa", "Cohen's κ"
        methods = ("Inter-rater agreement was assessed with Cohen's kappa; weighted "
                   "kappa for ordinal categories.")
        py = "sklearn.metrics.cohen_kappa_score(r1, r2)"
        r = "irr::kappa2(ratings)"
    else:
        primary, es, es_label = "cohen_kappa", "cohens_kappa", "Cohen's κ"
        methods = "Agreement was assessed with Cohen's kappa."
        py, r = "sklearn.metrics.cohen_kappa_score(r1, r2)", "irr::kappa2(ratings)"
    rec = AnalysisRecommendation(
        analysis_family="agreement",
        primary_test=primary,
        paired=True,
        alternative_test="bland_altman" if ot == CONTINUOUS else "weighted_kappa",
        effect_size=es,
        effect_size_label=es_label,
        assumptions=["same subjects/units measured by both methods",
                     "categorical ratings (for kappa)", "continuous (for ICC/BA)"],
        diagnostics_plan=["agreement plot / Bland-Altman", "confusion matrix for kappa"],
        visualization=["bland_altman_plot" if ot == CONTINUOUS else "confusion_matrix"],
        null_hypothesis="There is no agreement beyond chance.",
        alternative_hypothesis="There is agreement beyond chance.",
        why="Pearson correlation is NOT a measure of agreement (§12); kappa/ICC/"
            "Bland-Altman quantify agreement directly.",
        methods_sentence=methods,
        code_python=py,
        code_r=r,
        interpretation="Kappa/ICC close to 1 indicates strong agreement; report with CI.",
    )
    rec.warnings = _warn_guardrails(d)
    rec.confidence, rec.reasons = _confidence(d)
    return rec


# ---------------------------------------------------------------------------
# Router (§38)
# ---------------------------------------------------------------------------

def choose_analysis(design: StatisticalDesign) -> AnalysisRecommendation:
    """Deterministic routing — design first, distributions last."""
    d = design
    goal = d.inferential_goal

    # multiple-testing task: explicit goal, or "many hypotheses" context
    # with no outcome/predictor analysis to route (§19, §38)
    if (goal == GOAL_MULTIPLE_TESTS or
            (d.multiple_testing_context == "many" and
             (d.number_of_hypotheses or 0) > 10)):
        rec = AnalysisRecommendation(
            analysis_family="multiple_testing",
            primary_test="fdr_correction",
            paired=False,
            effect_size="effect_sizes_per_test",
            effect_size_label="Per-test effect sizes",
            assumptions=["predefined hypothesis family", "exchangeable tests for FDR"],
            visualization=["volcano_plot", "fdr_effect_plot"],
            null_hypothesis="All null hypotheses in the family are true.",
            alternative_hypothesis="At least one null in the family is false.",
            why="With many hypotheses, correction is required: Benjamini-Hochberg "
                "controls FDR (q), Holm controls FWER strongly (§19).",
            methods_sentence=("Where multiple comparisons were performed, P values "
                              "were adjusted using the Benjamini-Hochberg "
                              "false-discovery-rate procedure (q-values)."),
            code_python="statsmodels.stats.multitest.multipletests(pvals, method='fdr_bh')",
            code_r="p.adjust(pvals, method = 'BH')",
            interpretation="Report q-values alongside raw p-values.",
            multiple_testing="benjamini_hochberg",
        )
        rec.warnings = _warn_guardrails(d)
        rec.confidence, rec.reasons = _confidence(d)
        return rec

    # hierarchy per §42: time-to-event and rates first, then dependence,
    # then sample structure, then goal-based engines.
    if d.time_to_event or goal == GOAL_SURVIVAL:
        return survival_engine(d)
    if d.rate_data or goal == GOAL_INCIDENCE:
        return rate_engine(d)
    if (d.repeated_measures or d.clustered_structure or d.nested_structure
            or goal in (GOAL_HIERARCHICAL, GOAL_LONGITUDINAL)
            or (d.independent_or_paired == "repeated" and goal == GOAL_REPEATED)):
        return mixed_model_engine(d)
    if goal == GOAL_AGREEMENT:
        return agreement_engine(d)
    if goal == GOAL_PREDICT_CONTINUOUS or goal == GOAL_PREDICT_BINARY or \
       goal == GOAL_PREDICT_ORDINAL or goal == GOAL_PREDICT_COUNT or \
       (goal == GOAL_MULTIVARIATE and d.number_of_predictors and d.number_of_predictors >= 1):
        return regression_engine(d)
    if goal == GOAL_ASSOCIATION:
        return association_engine(d)
    if goal == GOAL_CATEGORICAL_ASSOC or (d.outcome_type in (NOMINAL, BINARY)
                                          and d.predictor_type in ("categorical", NOMINAL, BINARY)):
        return contingency_engine(d)
    if goal == GOAL_PROPORTIONS:
        return one_sample_engine(d) if d.number_of_groups in (None, 1) else contingency_engine(d)
    if goal in (GOAL_TWO_GROUPS,) or (d.number_of_groups == 2 and goal is None):
        return two_group_engine(d)
    if goal == GOAL_MULTI_GROUPS or (d.number_of_groups and d.number_of_groups > 2):
        return multigroup_engine(d)
    if goal == GOAL_PAIRED:
        return two_group_engine(d)
    if goal == GOAL_REPEATED:
        return multigroup_engine(d) if (d.number_of_groups or 3) > 2 else two_group_engine(d)
    if goal in (GOAL_ONE_SAMPLE, GOAL_ESTIMATE):
        return one_sample_engine(d)
    # Not enough to route: still return a structured "ask" recommendation.
    missing = d.missing_essentials()
    rec = AnalysisRecommendation(
        analysis_family="unknown",
        primary_test="ask_for_information",
        paired=False,
        alternative_test=None,
        confidence="LOW",
        why="Essential design information is missing; no test can be selected yet (§30).",
        reasons=missing,
        warnings=missing,
        interpretation="Provide the missing elements to obtain a recommendation.",
        null_hypothesis="—", alternative_hypothesis="—",
        assumptions=[], diagnostics_plan=[], visualization=[],
    )
    return rec
