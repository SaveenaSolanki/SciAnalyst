"""StatTest — a production-grade Statistical Inference Chooser.

Modes:
  Mode A — TEST CHOOSER: research question + experimental metadata → analysis
           recommendation (no data required).
  Mode B — DATA-AWARE ANALYSIS: dataset + question + metadata → design,
           diagnostics, fitted analysis, effect sizes, post-hoc, code.

Architecture (§36): deterministic rules (this package) + statistical
libraries (scipy/statsmodels/pingouin/lifelines) + optional LLM layer for
question interpretation. The deterministic engine makes the final routing
decision whenever possible.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any, Optional

import numpy as np

from .design import (
    StatisticalDesign, VariableSpec,
    GOAL_ESTIMATE, GOAL_ONE_SAMPLE, GOAL_TWO_GROUPS, GOAL_MULTI_GROUPS,
    GOAL_PAIRED, GOAL_REPEATED, GOAL_ASSOCIATION, GOAL_PREDICT_CONTINUOUS,
    GOAL_PREDICT_BINARY, GOAL_PREDICT_ORDINAL, GOAL_PREDICT_COUNT,
    GOAL_CATEGORICAL_ASSOC, GOAL_PROPORTIONS, GOAL_INCIDENCE, GOAL_SURVIVAL,
    GOAL_AGREEMENT, GOAL_MULTIVARIATE, GOAL_HIERARCHICAL, GOAL_LONGITUDINAL,
    GOAL_MULTIPLE_TESTS,
    CONTINUOUS, COUNT, BINARY, NOMINAL, ORDINAL, PROPORTION, RATE,
    TIME_TO_EVENT, IDENTIFIER,
)
from .questions import classify_goal, build_hypotheses, goal_label, detect_variable_type
from .engine import AnalysisRecommendation, choose_analysis
from .guards import run_guardrails
from . import support
from . import codegen
from . import diagnose
from .registry import REGISTRY, get_test, test_names

__all__ = [
    "StatisticalDesign", "VariableSpec", "AnalysisRecommendation",
    "recommend", "analyze", "report", "build_design", "classify_goal",
    "choose_analysis", "run_guardrails", "GOALS", "goal_label",
    "test_names", "get_test", "REGISTRY",
]

GOALS = {
    GOAL_ESTIMATE: "Estimate a population quantity",
    GOAL_ONE_SAMPLE: "Compare one sample with a reference",
    GOAL_TWO_GROUPS: "Compare two groups",
    GOAL_MULTI_GROUPS: "Compare more than two groups",
    GOAL_PAIRED: "Compare paired/matched observations",
    GOAL_REPEATED: "Compare repeated measurements",
    GOAL_ASSOCIATION: "Measure association",
    GOAL_PREDICT_CONTINUOUS: "Predict a continuous outcome",
    GOAL_PREDICT_BINARY: "Predict a binary outcome",
    GOAL_PREDICT_ORDINAL: "Predict an ordinal outcome",
    GOAL_PREDICT_COUNT: "Predict a count outcome",
    GOAL_CATEGORICAL_ASSOC: "Analyze categorical association",
    GOAL_PROPORTIONS: "Analyze proportions",
    GOAL_INCIDENCE: "Analyze incidence/rates",
    GOAL_SURVIVAL: "Analyze time-to-event/survival",
    GOAL_AGREEMENT: "Assess agreement/reproducibility",
    GOAL_MULTIVARIATE: "Analyze several predictors simultaneously",
    GOAL_HIERARCHICAL: "Analyze hierarchical/clustered data",
    GOAL_LONGITUDINAL: "Analyze longitudinal data",
    GOAL_MULTIPLE_TESTS: "Perform multiple hypothesis tests",
}


# ---------------------------------------------------------------------------
# Design builder
# ---------------------------------------------------------------------------

def build_design(question: str = "", **kwargs: Any) -> StatisticalDesign:
    """Build a StatisticalDesign from metadata kwargs + optional question."""
    d = StatisticalDesign(research_question=question)

    # question → goal (deterministic parser; explicit goal overrides)
    explicit_goal = kwargs.pop("inferential_goal", None)
    if explicit_goal is None and question:
        goal, scores = classify_goal(question)
        d.inferential_goal = goal
        if goal:
            d.notes = f"goal scores: {scores}"
    elif explicit_goal is not None:
        d.inferential_goal = explicit_goal
    if d.inferential_goal:
        h0, h1 = build_hypotheses(d.inferential_goal,
                                  outcome=kwargs.get("outcome_variable", "the outcome"),
                                  predictor=kwargs.get("predictor_variable", "the predictor"))
        d.null_hypothesis, d.alternative_hypothesis = h0, h1

    for field_name in ("outcome_variables", "predictor_variables", "covariates",
                       "confounders"):
        if field_name in kwargs and kwargs[field_name] is None:
            kwargs[field_name] = []
    for k, v in kwargs.items():
        if k in {"outcome_variable", "predictor_variable", "subject_identifier",
                 "blocking_variable", "exposure_time"}:
            if v:
                setattr(d, k + ("s" if k == "outcome_variable" else
                                "s" if k == "predictor_variable" else ""), [v] if k in
                        ("outcome_variable", "predictor_variable") else v)
            continue
        if hasattr(d, k):
            setattr(d, k, v)

    # derived: number of groups
    if d.number_of_groups is None and d.sample_size_by_group:
        d.number_of_groups = len(d.sample_size_by_group)
    if d.number_of_groups is None and d.predictor_type == "categorical" and d.predictor_variables:
        d.number_of_groups = 2  # minimal default; engines refine
    # derived: outcome/predictor types
    if d.outcome_type is None and d.outcome_variables:
        d.outcome_type = CONTINUOUS  # conservative default, refined in Mode B
    if d.predictor_type is None and d.predictor_variables:
        d.predictor_type = "categorical"
    # derived: dependence
    if d.independent_or_paired == "repeated":
        d.repeated_measures = True
    if d.longitudinal:
        d.repeated_measures = True
    return d


# ---------------------------------------------------------------------------
# Mode A — Test chooser
# ---------------------------------------------------------------------------

def recommend(question: str = "", *, inferential_goal: Optional[str] = None,
              outcome_variable: Optional[str] = None,
              outcome_type: Optional[str] = None,
              predictor_variable: Optional[str] = None,
              predictor_type: Optional[str] = None,
              number_of_groups: Optional[int] = None,
              independent_or_paired: Optional[str] = None,
              experimental_unit: str = "",
              sample_size_total: Optional[int] = None,
              sample_size_by_group: Optional[dict] = None,
              n_biological: Optional[int] = None,
              n_technical: Optional[int] = None,
              covariates: Optional[list] = None,
              confounders: Optional[list] = None,
              repeated_measures: bool = False,
              longitudinal: bool = False,
              nested_structure: bool = False,
              clustered_structure: bool = False,
              subject_identifier: Optional[str] = None,
              study_design: Optional[str] = None,
              time_to_event: bool = False,
              rate_data: bool = False,
              exposure_time: Optional[str] = None,
              count_data: bool = False,
              ordinal_data: bool = False,
              distribution_family: Optional[str] = None,
              expected_cell_counts: Optional[str] = None,
              censored_data: bool = False,
              multiple_testing_context: str = "none",
              number_of_hypotheses: Optional[int] = None,
              desired_alpha: float = 0.05,
              directional_hypothesis: str = "two_sided",
              confidence_level: float = 0.95,
              missing_percentage: Optional[float] = None,
              **extra: Any) -> AnalysisRecommendation:
    """Mode A — recommend an analysis from question + experimental metadata.

    Returns an :class:`AnalysisRecommendation` (JSON-serialisable via
    ``.to_dict()``).
    """
    d = build_design(
        question=question, inferential_goal=inferential_goal,
        outcome_variables=[outcome_variable] if outcome_variable else [],
        outcome_type=outcome_type,
        predictor_variables=[predictor_variable] if predictor_variable else [],
        predictor_type=predictor_type,
        number_of_groups=number_of_groups,
        independent_or_paired=independent_or_paired,
        experimental_unit=experimental_unit,
        sample_size_total=sample_size_total,
        sample_size_by_group=sample_size_by_group,
        n_biological=n_biological, n_technical=n_technical,
        covariates=covariates or [], confounders=confounders or [],
        repeated_measures=repeated_measures, longitudinal=longitudinal,
        nested_structure=nested_structure, clustered_structure=clustered_structure,
        subject_identifier=subject_identifier, study_design=study_design,
        time_to_event=time_to_event, rate_data=rate_data,
        exposure_time=exposure_time, count_data=count_data,
        ordinal_data=ordinal_data, distribution_family=distribution_family,
        expected_cell_counts=expected_cell_counts, censored_data=censored_data,
        multiple_testing_context=multiple_testing_context,
        number_of_hypotheses=number_of_hypotheses,
        desired_alpha=desired_alpha,
        directional_hypothesis=directional_hypothesis,
        confidence_level=confidence_level,
        missing_percentage=missing_percentage,
    )
    rec = choose_analysis(d)
    _finalize(rec, d)
    return rec


def _finalize(rec: AnalysisRecommendation, d: StatisticalDesign) -> None:
    """Fill post-hoc, corrections, viz, code, methods from the recommendation."""
    if rec.primary_test in ("ask_for_information",):
        return
    if not rec.posthoc:
        rec.posthoc = support.posthoc_for(rec.primary_test)
    if rec.multiple_testing is None and rec.posthoc:
        rec.multiple_testing = "benjamini_hochberg"
    if not rec.visualization:
        rec.visualization = support.visualize_for(rec.analysis_family)
    if not rec.methods_sentence:
        rec.methods_sentence = support.methods_sentence_for(rec)
    if not rec.code_python:
        rec.code_python = codegen.generate_python(rec, d)
    if not rec.code_r:
        rec.code_r = codegen.generate_r(rec, d)
    if rec.effect_size and not rec.effect_size_label:
        rec.effect_size_label = support.describe_effect_size(rec.effect_size)
    rec.design_summary = _design_summary(d)
    rec.interpretation = rec.interpretation or (
        "Report the effect size with its confidence interval; significance alone "
        "is not sufficient (§21).")


def _design_summary(d: StatisticalDesign) -> dict[str, Any]:
    return {
        "research_question": d.research_question,
        "outcome": d.outcome_variables,
        "outcome_type": d.outcome_type,
        "predictor": d.predictor_variables,
        "predictor_type": d.predictor_type,
        "groups": d.number_of_groups,
        "independent_or_paired": d.independent_or_paired,
        "experimental_unit": d.experimental_unit,
        "sample_size_total": d.sample_size_total,
        "sample_size_by_group": d.sample_size_by_group,
        "covariates": d.covariates,
        "multiple_testing": d.multiple_testing_context,
        "goal": d.inferential_goal,
        "goal_label": goal_label(d.inferential_goal),
        "alpha": d.desired_alpha,
        "directional": d.directional_hypothesis,
        "confidence_level": d.confidence_level,
    }


# ---------------------------------------------------------------------------
# Mode B — data-aware analysis
# ---------------------------------------------------------------------------

def analyze(df: Any, question: str = "",
            outcome: Optional[str] = None,
            predictors: Optional[list] = None,
            subject_identifier: Optional[str] = None,
            covariates: Optional[list] = None,
            **design_kwargs: Any) -> dict[str, Any]:
    """Mode B — data-aware analysis.

    Returns a dict with: design, recommendation, descriptive statistics,
    assumption diagnostics, execution results (fitted model where feasible),
    effect sizes + CIs, post-hoc, multiple testing, code, and the §32 report.
    """
    import pandas as pd
    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame(df)
    d = build_design(question=question, **design_kwargs)

    # ---- variable typing from metadata + context (§5) ----------------------
    for col in df.columns:
        c = str(col)
        if c == subject_identifier and subject_identifier:
            role = "identifier"
        elif c == outcome:
            role = "outcome"
        elif covariates and c in covariates:
            role = "covariate"
        else:
            role = "predictor"
        vtype = detect_variable_type(
            c, dtype=str(df[c].dtype), unique_values=df[c].nunique(dropna=True),
            values=df[c].dropna().head(50).tolist(), role=role)
        d.variables[c] = VariableSpec(name=c, role=role, type=vtype,
                                      dtype=str(df[c].dtype),
                                      unique_values=int(df[c].nunique(dropna=True)))
    if outcome:
        d.outcome_variables = [outcome]
        d.outcome_type = d.variables[outcome].type if outcome in d.variables else None
    if predictors:
        d.predictor_variables = predictors
        ptypes = {d.variables[p].type for p in predictors if p in d.variables}
        d.predictor_type = ("categorical" if any(t in (NOMINAL, BINARY, ORDINAL) for t in ptypes)
                            else "continuous" if ptypes else "categorical")
    if d.subject_identifier is None and subject_identifier:
        d.subject_identifier = subject_identifier
    if d.sample_size_total is None:
        d.sample_size_total = len(df)
    d.dataset_shape = df.shape

    # ---- descriptive stats & diagnostics -----------------------------------
    desc: dict[str, Any] = {}
    diag: dict[str, Any] = {}
    if outcome and outcome in df.columns:
        vals = pd.to_numeric(df[outcome], errors="coerce").dropna()
        if len(vals):
            try:
                from scianalyst.scistats import summary_stats
                desc[outcome] = summary_stats(vals.tolist())
            except Exception:
                desc[outcome] = {"mean": float(vals.mean()), "std": float(vals.std()),
                                 "n": int(len(vals))}
        diag["missingness"] = diagnose.missingness_report(df)
        diag["constant_columns"] = diagnose.constant_columns(df)
        if d.outcome_type in (CONTINUOUS,):
            diag["normality"] = diagnose.normality_diagnostics(vals.tolist(), label=outcome)
    if d.outcome_type in (COUNT, RATE) and outcome in df.columns:
        vals = pd.to_numeric(df[outcome], errors="coerce").dropna()
        if len(vals):
            diag["overdispersion"] = diagnose.overdispersion_check(
                [float(vals.mean())], [float(vals.var(ddof=1))])

    # ---- execute the recommended analysis where feasible --------------------
    rec = choose_analysis(d)
    _finalize(rec, d)
    execution = _execute(rec, d, df, outcome, predictors, subject_identifier,
                         covariates)

    # merge diagnostics into execution view
    execution["diagnostics"] = diag
    execution["descriptive_statistics"] = desc

    return {
        "design": d.to_dict(),
        "recommendation": rec.to_dict(),
        "execution": execution,
        "report": report(rec, d, execution),
        "json": rec.to_dict(),
    }


def _execute(rec: AnalysisRecommendation, d: StatisticalDesign, df: Any,
             outcome: Optional[str], predictors: Optional[list],
             subject_identifier: Optional[str],
             covariates: Optional[list]) -> dict[str, Any]:
    """Fit the primary analysis where the libraries + data allow."""
    import pandas as pd
    from scipy import stats

    res: dict[str, Any] = {"fitted": False, "note": ""}
    y = pd.to_numeric(df[outcome], errors="coerce") if outcome and outcome in df.columns else None

    try:
        if rec.primary_test == "welch_t_test" and predictors and outcome:
            g = df[predictors[0]]
            labels = g.dropna().unique()
            if len(labels) == 2:
                g1 = y[g == labels[0]].dropna(); g2 = y[g == labels[1]].dropna()
                t, p = stats.ttest_ind(g1, g2, equal_var=False)
                ci = support.mean_diff_ci(g1.tolist(), g2.tolist(), d.confidence_level)
                res.update(fitted=True, statistic=float(t), p_value=float(p),
                           groups=[str(labels[0]), str(labels[1])],
                           mean1=float(g1.mean()), mean2=float(g2.mean()),
                           mean_difference=float(g1.mean() - g2.mean()),
                           ci_95=ci,
                           hedges_g=support.hedges_g(g1.tolist(), g2.tolist()))
        elif rec.primary_test == "paired_t" and predictors and outcome and subject_identifier:
            # requires paired structure in data: two time points per subject
            time_col = predictors[0]
            piv = df.pivot_table(index=subject_identifier, columns=time_col,
                                 values=outcome, aggfunc="first").dropna()
            if piv.shape[1] == 2:
                a, b = piv.iloc[:, 0].dropna(), piv.iloc[:, 1].dropna()
                t, p = stats.ttest_rel(a, b)
                diffs = (b - a).tolist()
                res.update(fitted=True, statistic=float(t), p_value=float(p),
                           mean_paired_difference=float(np.mean(diffs)),
                           ci_95=support.paired_diff_ci(diffs, d.confidence_level),
                           cohens_dz=support.cohens_dz(diffs))
        elif rec.primary_test == "one_sample_t" and outcome:
            t, p = stats.ttest_1samp(y.dropna(), popmean=0.0)
            res.update(fitted=True, statistic=float(t), p_value=float(p),
                       mean=float(y.mean()))
        elif rec.primary_test in ("pearson", "spearman") and predictors and outcome:
            x = pd.to_numeric(df[predictors[0]], errors="coerce")
            xy = pd.concat([x, y], axis=1).dropna()
            fn = stats.pearsonr if rec.primary_test == "pearson" else stats.spearmanr
            r, p = fn(xy.iloc[:, 0], xy.iloc[:, 1])
            ci = support.pearson_ci(float(r), len(xy), d.confidence_level) if rec.primary_test == "pearson" else support.spearman_ci(float(r), len(xy), d.confidence_level)
            res.update(fitted=True, statistic=float(r), p_value=float(p),
                       n=len(xy), ci_95=ci)
        elif rec.primary_test in ("chi_square", "fisher_exact") and predictors and outcome:
            table = pd.crosstab(df[predictors[0]], df[outcome])
            if table.size:
                chi2, p, dof, exp = stats.chi2_contingency(table)
                res.update(fitted=True, table=table.values.tolist(),
                           statistic=float(chi2), p_value=float(p),
                           min_expected=float(exp.min()))
                if rec.primary_test == "fisher_exact" and table.shape == (2, 2):
                    or_, p = stats.fisher_exact(table.values)
                    res["odds_ratio"] = float(or_)
                    res["p_value_fisher"] = float(p)
        elif rec.primary_test in ("one_way_anova", "welch_anova", "kruskal_wallis") and predictors and outcome:
            g = df[predictors[0]]
            groups = [y[g == lab].dropna().values for lab in g.dropna().unique()]
            groups = [gx for gx in groups if len(gx) > 0]
            if len(groups) >= 2:
                if rec.primary_test == "kruskal_wallis":
                    H, p = stats.kruskal(*groups)
                else:
                    F, p = stats.f_oneway(*groups)
                    H = float(F)
                res.update(fitted=True, statistic=float(H), p_value=float(p),
                           n_groups=len(groups),
                           group_means=[float(np.mean(gx)) for gx in groups],
                           group_sizes=[len(gx) for gx in groups])
                # Welch ANOVA via pingouin for the Welch variant
                if rec.primary_test == "welch_anova":
                    try:
                        import pingouin as pg
                        wa = pg.welch_anova(data=df, dv=outcome, between=predictors[0])
                        res["welch_f"] = float(wa["F"].iloc[0])
                        res["welch_p"] = float(wa["p-unc"].iloc[0])
                    except Exception:
                        pass
                # post-hoc
                if rec.posthoc == "games_howell":
                    try:
                        import pingouin as pg
                        ph = pg.pairwise_gameshowell(data=df, dv=outcome, between=predictors[0])
                        res["posthoc"] = ph.round(4).to_dict("records")
                    except Exception:
                        pass
                elif rec.posthoc == "dunn":
                    try:
                        import scikit_posthocs as sp
                        ph = sp.posthoc_dunn(df, val_col=outcome, group_col=predictors[0],
                                             p_adjust="fdr_bh")
                        res["posthoc"] = ph.round(4).to_dict("index")
                    except Exception:
                        pass
                elif rec.posthoc == "tukey_hsd":
                    try:
                        from statsmodels.stats.multicomp import pairwise_tukeyhsd
                        ph = pairwise_tukeyhsd(df[outcome], df[predictors[0]])
                        res["posthoc"] = ph.summary().as_array().tolist()
                    except Exception:
                        pass
        elif rec.primary_test in ("logistic_regression",) and predictors and outcome:
            import statsmodels.api as sm
            X = pd.get_dummies(df[predictors], drop_first=True).astype(float)
            yb = (df[outcome] != df[outcome].iloc[0]).astype(int)
            model = sm.Logit(yb, sm.add_constant(X)).fit(disp=False)
            ors = np.exp(model.params)
            cis = np.exp(model.conf_int())
            res.update(fitted=True, coefficients=model.params.round(4).to_dict(),
                       odds_ratios=ors.round(4).to_dict(),
                       ci_95={str(k): [float(cis.loc[k, 0]), float(cis.loc[k, 1])]
                              for k in cis.index},
                       p_values=model.pvalues.round(4).to_dict(),
                       pseudo_r2=float(model.prsquared))
        elif rec.primary_test in ("multiple_regression", "simple_linear_regression") and predictors and outcome:
            import statsmodels.api as sm
            X = df[predictors].apply(pd.to_numeric, errors="coerce")
            model = sm.OLS(y, sm.add_constant(X)).fit()
            res.update(fitted=True, coefficients=model.params.round(4).to_dict(),
                       p_values=model.pvalues.round(4).to_dict(),
                       ci_95={str(k): [float(v[0]), float(v[1])]
                              for k, v in model.conf_int().iterrows()},
                       r_squared=float(model.rsquared),
                       adj_r_squared=float(model.rsquared_adj))
        elif rec.primary_test == "poisson_regression" and predictors and outcome:
            import statsmodels.api as sm
            X = df[predictors].apply(pd.to_numeric, errors="coerce")
            model = sm.GLM(y, sm.add_constant(X), family=sm.families.Poisson()).fit()
            res.update(fitted=True, coefficients=model.params.round(4).to_dict(),
                       p_values=model.pvalues.round(4).to_dict(),
                       rate_ratios=np.exp(model.params).round(4).to_dict())
        elif rec.primary_test == "cox" and d.time_to_event:
            import lifelines
            time_col = d.variables.get("time")
            event_col = d.variables.get("event")
            if time_col and event_col:
                cph = lifelines.CoxPHFitter().fit(df, duration_col=time_col,
                                                  event_col=event_col)
                res.update(fitted=True,
                           hazard_ratios=np.exp(cph.params_).round(4).to_dict(),
                           ci_95={str(k): [float(cph.confidence_intervals_.loc[k, "95% lower-bound"]),
                                           float(cph.confidence_intervals_.loc[k, "95% upper-bound"])]
                                  for k in cph.params_.index})
        elif rec.primary_test == "mcnemar" and predictors and outcome:
            table = pd.crosstab(df[predictors[0]], df[outcome])
            if table.shape == (2, 2):
                b = float(table.values[0, 1]); c = float(table.values[1, 0])
                chi2 = (b - c) ** 2 / (b + c) if (b + c) else 0.0
                res.update(fitted=True, statistic=float(chi2),
                           p_value=float(stats.chi2.sf(chi2, 1)),
                           discordant=[b, c])
        elif rec.primary_test == "cohen_kappa" and predictors and outcome:
            from sklearn.metrics import cohen_kappa_score
            k = cohen_kappa_score(df[predictors[0]].astype(str), df[outcome].astype(str))
            res.update(fitted=True, kappa=float(k))
        elif rec.primary_test == "binomial_test" and outcome:
            yb = df[outcome].dropna()
            k = int((yb != yb.iloc[0]).sum()) if yb.nunique() == 2 else int(yb.sum())
            bt = stats.binomtest(k, len(yb), p=0.5)
            res.update(fitted=True, k=k, n=len(yb), proportion=float(k / len(yb)),
                       p_value=float(bt.pvalue),
                       ci_95=[float(bt.proportion_ci().low), float(bt.proportion_ci().high)])
        elif rec.primary_test == "fdr_correction":
            pvals = design_kwargs_pvals()
            if pvals:
                res.update(fitted=True,
                           corrections=support.correct_pvalues(pvals, "benjamini_hochberg"))
    except Exception as e:  # graceful degradation — recommend + code remain valid
        res["note"] = f"Execution incomplete: {type(e).__name__}: {e}"

    return res


def design_kwargs_pvals() -> list[float]:
    """Hook for callers to supply p-values for multiple-testing Mode B."""
    return []


# ---------------------------------------------------------------------------
# §32 — Report formatter
# ---------------------------------------------------------------------------

def report(rec: AnalysisRecommendation, design: Optional[StatisticalDesign] = None,
           execution: Optional[dict] = None) -> str:
    """Format the recommendation in the §32 markdown structure."""
    if rec.primary_test == "ask_for_information":
        lines = ["### Statistical question", design.research_question or "—",
                 "", "### Missing information (cannot select a test yet)",
                 *[f"- {m}" for m in (rec.warnings or rec.reasons or ["essential design elements"])],
                 "", "### Selection confidence", "LOW"]
        return "\n".join(lines)

    L = []
    A = L.append
    ds = rec.design_summary
    A("### Statistical question")
    q = (design.research_question if design and design.research_question
         else ds.get("research_question") or rec.null_hypothesis or "—")
    A(q)
    A("")
    A("### Design recognized")
    A(f"- Outcome: {', '.join(ds['outcome']) or '—'} ({ds.get('outcome_type') or ''})")
    A(f"- Predictor: {', '.join(ds['predictor']) or '—'} ({ds.get('predictor_type') or ''})")
    A(f"- Groups: {ds['groups'] or '—'}")
    A(f"- Independent/paired: {ds['independent_or_paired'] or '—'}")
    A(f"- Experimental unit: {ds['experimental_unit'] or '—'}")
    A(f"- Sample size: {ds['sample_size_total'] or '—'}"
      + (f" (per group: {ds['sample_size_by_group']})" if ds.get("sample_size_by_group") else ""))
    A(f"- Covariates: {', '.join(ds['covariates']) or 'none'}")
    A(f"- Multiple testing: {ds['multiple_testing'] or 'none'}")
    A("")
    A("### Recommended primary analysis")
    A(f"**{rec.primary_test.replace('_', ' ').title()}**"
      + (f"  *(family: {rec.analysis_family})*" if rec.analysis_family else ""))
    A("")
    A("### Why this is appropriate")
    A(rec.why or "See reasons below.")
    A("")
    A("### Null hypothesis")
    A(rec.null_hypothesis or "—")
    A("")
    A("### Alternative hypothesis")
    A(rec.alternative_hypothesis or "—")
    A("")
    A("### Assumptions")
    for i, a in enumerate(rec.assumptions or ["—"], 1):
        A(f"{i}. {a}")
    A("")
    A("### Assumption diagnostics")
    for i, d_ in enumerate(rec.diagnostics_plan or ["—"], 1):
        A(f"{i}. {d_}")
    A("")
    A("### Robust alternative")
    A(rec.alternative_test.replace("_", " ").title() if rec.alternative_test else "—")
    A("")
    A("### Effect size")
    A(f"{rec.effect_size_label or rec.effect_size or '—'}"
      + (" (mandatory — do not report significance alone, §21)" if rec.effect_size else ""))
    A("")
    A(f"### Confidence interval\n{int(rec.confidence_interval * 100)}% CI "
      "recommended for the primary estimate.")
    A("")
    A("### Post-hoc analysis")
    A(rec.posthoc.replace("_", " ").title() if rec.posthoc else "Not applicable")
    A("")
    A("### Multiple-testing correction")
    A(rec.multiple_testing.replace("_", " ").title() if rec.multiple_testing else "Not applicable")
    A("")
    A("### Recommended visualization")
    for v in rec.visualization or ["—"]:
        A(f"- {v}")
    A("")
    A("### Interpretation guidance")
    A(rec.interpretation or "—")
    A("")
    A("### Methods-ready sentence")
    A(rec.methods_sentence or "—")
    A("")
    A("### Optional code")
    A("**Python:**")
    A("```python")
    A(rec.code_python or "# —")
    A("```")
    A("**R:**")
    A("```r")
    A(rec.code_r or "# —")
    A("```")

    if execution and execution.get("fitted"):
        A("")
        A("### Mode B execution results")
        for k, v in execution.items():
            if k in ("diagnostics", "descriptive_statistics", "note"):
                continue
            if k == "posthoc":
                A(f"- post-hoc: {v}")
            elif isinstance(v, dict):
                A(f"- {k}: {v}")
            else:
                A(f"- {k}: {v}")
    if execution and execution.get("diagnostics"):
        A("")
        A("### Assumption diagnostics (data)")
        for k, v in execution["diagnostics"].items():
            A(f"- {k}: {v}")
    if execution and execution.get("descriptive_statistics"):
        A("")
        A("### Descriptive statistics")
        for var, s in execution["descriptive_statistics"].items():
            A(f"- {var}: {s}")

    A("")
    A("### Warnings")
    for w in rec.warnings or ["None"]:
        A(f"- {w}")
    A("")
    A("### Selection confidence")
    A(f"{rec.confidence}")
    for r_ in rec.reasons or []:
        A(f"- Reason: {r_}")
    return "\n".join(L)
