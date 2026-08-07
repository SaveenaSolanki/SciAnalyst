"""Module 1 & 2 — Research-question parser and variable-type detector.

The parser classifies a free-text research question into one of the
20 inferential goals (§4) using deterministic keyword scoring, and builds
H0/H1 sentence templates. The variable detector classifies variables from
metadata + context, never from numeric storage alone (§5).
"""
from __future__ import annotations

import re
from typing import Any, Optional

from .design import (
    GOAL_ESTIMATE, GOAL_ONE_SAMPLE, GOAL_TWO_GROUPS, GOAL_MULTI_GROUPS,
    GOAL_PAIRED, GOAL_REPEATED, GOAL_ASSOCIATION, GOAL_PREDICT_CONTINUOUS,
    GOAL_PREDICT_BINARY, GOAL_PREDICT_ORDINAL, GOAL_PREDICT_COUNT,
    GOAL_CATEGORICAL_ASSOC, GOAL_PROPORTIONS, GOAL_INCIDENCE, GOAL_SURVIVAL,
    GOAL_AGREEMENT, GOAL_MULTIVARIATE, GOAL_HIERARCHICAL, GOAL_LONGITUDINAL,
    GOAL_MULTIPLE_TESTS,
    CONTINUOUS, COUNT, BINARY, NOMINAL, ORDINAL, PROPORTION, RATE,
    TIME_TO_EVENT, IDENTIFIER, DATETIME, VARIABLE_TYPES,
)

# ---------------------------------------------------------------------------
# Goal classifier
# ---------------------------------------------------------------------------

GOAL_PATTERNS: list[tuple[str, float, list[str]]] = [
    # (goal, weight, keywords)
    (GOAL_SURVIVAL, 3.0, ["survival", "time to event", "time-to-event", "hazard",
                          "censored", "censoring", "kaplan", "progression-free",
                          "overall survival", "death", "mortality", "recurrence"]),
    (GOAL_INCIDENCE, 3.0, ["incidence", "person-year", "person-time", "rate ratio",
                           "patient-year", "incidence rate", "events per"]),
    (GOAL_AGREEMENT, 3.0, ["agreement", "reproducibility", "inter-rater", "intra-rater",
                           "kappa", "bland-altman", "concordance", "icc"]),
    (GOAL_PREDICT_COUNT, 2.5, ["predict count", "number of events", "count outcome",
                               "poisson", "gene counts", "read counts", "mutation count"]),
    (GOAL_PREDICT_BINARY, 2.5, ["predict.*(binary|yes|responder|disease|outcome)",
                                "classification", "logistic", "odds of", "probability of",
                                "risk of (disease|event|relapse)", "readmission",
                                "readmitted", "remission", "rejection", "responder"]),
    (GOAL_PREDICT_ORDINAL, 2.5, ["ordinal", "ordered categories", "likert", "staging",
                                 "grade", "severity score"]),
    (GOAL_CATEGORICAL_ASSOC, 2.5, ["contingency", "association between.*(categor|nominal)",
                                   "chi-square", "chi squared", "independence of",
                                   "enrichment of categories"]),
    (GOAL_PROPORTIONS, 2.5, ["proportion", "percentage", "fraction of", "rate of (response|success)",
                             "response rate", "event rate", "success rate",
                             "binomial"]),
    (GOAL_REPEATED, 3.0, ["repeated measures", "repeated measurements", "over time",
                          "longitudinal", "follow-up", "visit", "week 0.*week",
                          "time course"]),
    (GOAL_LONGITUDINAL, 3.0, ["longitudinal", "trajectory", "growth curve", "over time",
                              "repeated measurements over"]),
    (GOAL_HIERARCHICAL, 3.0, ["nested", "hierarchical", "clustered", "cluster",
                              "within (mice|patients|hospitals|sites|cages)",
                              "mixed model", "random effect", "multilevel"]),
    (GOAL_PAIRED, 3.0, ["paired", "matched", "before and after", "pre-post",
                        "pre and post", "same patients", "same subjects",
                        "cross-over", "crossover", "within-subject"]),
    (GOAL_MULTI_GROUPS, 2.0, ["more than two", "3 groups", "three groups", "multiple groups",
                              "several groups", "multiple conditions", "across groups",
                              "three genotypes", "three treatments", "three conditions",
                              "three doses", "three strains", "four groups", "five groups",
                              "anova", "among (3|three|multiple|several)"]),
    (GOAL_TWO_GROUPS, 2.0, ["two groups", "2 groups", "compare (a|the) (two|2)",
                            "between groups", "group comparison", "treated vs",
                            "treated versus", "drug vs", "case vs", "mutant vs",
                            "different between", "differ between"]),
    (GOAL_ONE_SAMPLE, 2.0, ["one-sample", "single sample", "against a reference",
                            "reference value", "known value", "population mean of",
                            "differs from (the )?(expected|theoretical|normal) value"]),
    (GOAL_ESTIMATE, 1.0, ["estimate", "confidence interval for", "prevalence of",
                          "what is the (mean|median|rate)"]),
    (GOAL_MULTIVARIATE, 2.0, ["multiple predictors", "several predictors", "adjusted for",
                              "controlling for", "independent predictors", "risk factors",
                              "which factors", "multivariate", "multivariable"]),
    (GOAL_MULTIPLE_TESTS, 2.0, ["multiple testing", "many hypotheses", "genome-wide",
                                "fdr", "false discovery", "thousands of", "500 tests",
                                "multiple comparisons correction"]),
    (GOAL_ASSOCIATION, 2.0, ["association", "correlation", "correlated", "related to",
                             "associated with", "relationship between"]),
    (GOAL_PREDICT_CONTINUOUS, 2.0, ["predict", "regression", "explain.*variance",
                                    "predictor of", "forecast"]),
]

# stop/go tokens that veto certain goals (context guards)
VETOES: dict[str, list[str]] = {
    GOAL_SURVIVAL: [],
    GOAL_INCIDENCE: [],
    GOAL_AGREEMENT: [],
    GOAL_PREDICT_COUNT: [],
    GOAL_PREDICT_BINARY: [],
    GOAL_PREDICT_ORDINAL: [],
    GOAL_CATEGORICAL_ASSOC: [],
    GOAL_PROPORTIONS: [],
    GOAL_REPEATED: [],
    GOAL_LONGITUDINAL: [],
    GOAL_HIERARCHICAL: [],
    GOAL_PAIRED: ["independent"],
    GOAL_MULTI_GROUPS: ["two groups"],
    GOAL_TWO_GROUPS: ["more than two"],
    GOAL_ONE_SAMPLE: ["two groups", "between"],
    GOAL_ESTIMATE: ["compare", "differ", "association"],
    GOAL_MULTIVARIATE: [],
    GOAL_MULTIPLE_TESTS: [],
    GOAL_ASSOCIATION: ["predict"],
    GOAL_PREDICT_CONTINUOUS: [],
}


def classify_goal(question: str) -> tuple[Optional[str], dict[str, float]]:
    """Return (goal, scores) for a research-question string.

    Deterministic keyword scoring with veto guards. The LLM layer may
    override with explicit ``inferential_goal``; this is the fallback.
    """
    q = (question or "").lower()
    scores: dict[str, float] = {}
    for goal, weight, kws in GOAL_PATTERNS:
        s = 0.0
        for kw in kws:
            if re.search(kw, q):
                s += weight
        if s > 0:
            scores[goal] = s
    for goal, vetoes in VETOES.items():
        for v in vetoes:
            if v in q:
                scores.pop(goal, None)
    if not scores:
        return None, {}
    best = max(scores, key=scores.get)
    return best, scores


def goal_label(goal: Optional[str]) -> str:
    from .design import GOALS
    return GOALS.get(goal, "unknown")


def build_hypotheses(goal: str, outcome: str = "the outcome",
                     predictor: str = "the groups") -> tuple[str, str]:
    """Return (H0, H1) sentence templates for a goal."""
    H = {
        GOAL_ESTIMATE: (f"There is no specific value of {outcome} to reject (estimation only).",
                        f"Estimate {outcome} with a confidence interval."),
        GOAL_ONE_SAMPLE: (f"The population mean of {outcome} equals the reference value.",
                          f"The population mean of {outcome} differs from the reference value."),
        GOAL_TWO_GROUPS: (f"The population means of {outcome} are equal across {predictor}.",
                          f"The population means of {outcome} differ across {predictor}."),
        GOAL_MULTI_GROUPS: (f"All group means of {outcome} are equal across {predictor}.",
                            f"At least one group mean of {outcome} differs."),
        GOAL_PAIRED: (f"The mean paired difference of {outcome} is zero.",
                      f"The mean paired difference of {outcome} is not zero."),
        GOAL_REPEATED: (f"The mean of {outcome} is the same at all time points.",
                        f"The mean of {outcome} changes over time."),
        GOAL_ASSOCIATION: (f"There is no association between {predictor} and {outcome} (ρ = 0).",
                           f"There is an association between {predictor} and {outcome}."),
        GOAL_PREDICT_CONTINUOUS: (f"{predictor} has no linear effect on {outcome} (β = 0).",
                                  f"{predictor} has a non-zero effect on {outcome}."),
        GOAL_PREDICT_BINARY: (f"The odds of the outcome do not depend on {predictor} (OR = 1).",
                              f"The odds of the outcome depend on {predictor} (OR ≠ 1)."),
        GOAL_PREDICT_ORDINAL: (f"The odds of being in a higher category do not depend on {predictor}.",
                               f"The odds of being in a higher category change with {predictor}."),
        GOAL_PREDICT_COUNT: (f"The expected count does not change with {predictor} (rate ratio = 1).",
                             f"The expected count changes with {predictor}."),
        GOAL_CATEGORICAL_ASSOC: ("The row and column variables are independent.",
                                 "The row and column variables are associated."),
        GOAL_PROPORTIONS: (f"The proportion equals the reference value.",
                           f"The proportion differs from the reference value."),
        GOAL_INCIDENCE: ("The incidence rates are equal across groups.",
                         "The incidence rates differ across groups."),
        GOAL_SURVIVAL: ("The survival distributions are equal across groups (HR = 1).",
                        "The survival distributions differ across groups (HR ≠ 1)."),
        GOAL_AGREEMENT: ("There is no agreement beyond chance between measurements.",
                         "There is agreement beyond chance between measurements."),
        GOAL_MULTIVARIATE: (f"None of the predictors {predictor} has an effect on {outcome}.",
                            f"At least one predictor has an effect on {outcome}."),
        GOAL_HIERARCHICAL: ("There is no effect of the predictor given the hierarchical structure.",
                            "There is an effect of the predictor given the hierarchical structure."),
        GOAL_LONGITUDINAL: ("There is no change in the outcome trajectory.",
                            "The outcome trajectory changes over time."),
        GOAL_MULTIPLE_TESTS: ("All null hypotheses in the family are true.",
                              "At least one null hypothesis in the family is false."),
    }
    return H.get(goal, ("", ""))


# ---------------------------------------------------------------------------
# Variable-type detector (§5)
# ---------------------------------------------------------------------------

IDENTIFIER_HINTS = re.compile(
    r"(^|_)(id|ids|subject|subject_id|sample|sample_id|patient|patient_id|"
    r"barcode|accession|code)(_|$)|_id$|^id$", re.I)
TIME_HINTS = re.compile(r"(^|_)(time|time_point|visit|day|week|month|year|"
                        r"followup|follow_up|survival_time|os|pfs|ttm)(_|$)", re.I)
EVENT_HINTS = re.compile(r"(^|_)(event|status|death|censor|censored|relapse|"
                         r"recurrence|progression|vital)(_|$)", re.I)
COUNT_HINTS = re.compile(r"(^|_)(count|counts|number|n_|reads|events|mutations|"
                         r"incidence|freq|frequency)(_|$)|^n$|_n$", re.I)
RATE_HINTS = re.compile(r"rate|per_|person.?time|person.?year", re.I)
PROPORTION_HINTS = re.compile(r"proportion|fraction|percent|pct|ratio_success|"
                              r"success_rate", re.I)
ORDINAL_HINTS = re.compile(r"likert|rank|stage|grade|severity|level_|class_|"
                           r"ordinal|quintile|tertile|quartile", re.I)

ORDINAL_LEVELS = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10"}
BINARY_VALUES = {("0", "1"), ("no", "yes"), ("n", "y"), ("false", "true"),
                 ("f", "t"), ("male", "female"), ("m", "f"), ("control", "treated"),
                 ("ctrl", "trt"), ("-", "+"), ("neg", "pos")}


def detect_variable_type(
    name: str,
    dtype: Optional[str] = None,
    unique_values: Optional[int] = None,
    values: Optional[list] = None,
    role: str = "predictor",
) -> str:
    """Classify a variable from metadata + context (§5).

    Never infers purely from numeric storage: {0,1} may be binary;
    1..5 may be ordinal Likert; integer counts may be category codes.
    Priority: name hints → value-set structure → dtype fallback.
    """
    n = (name or "").strip().lower()
    if IDENTIFIER_HINTS.search(n):
        return IDENTIFIER
    if TIME_HINTS.search(n) and EVENT_HINTS.search(n):
        return TIME_TO_EVENT
    if RATE_HINTS.search(n):
        return RATE
    if COUNT_HINTS.search(n):
        return COUNT
    if PROPORTION_HINTS.search(n):
        return PROPORTION
    if ORDINAL_HINTS.search(n):
        return ORDINAL

    vals = [str(v).strip().lower() for v in values] if values else []
    uniq = set(vals)
    if len(uniq) == 2:
        pair = tuple(sorted(uniq))
        if pair in BINARY_VALUES or all(v in {"0", "1"} for v in uniq):
            return BINARY
        return NOMINAL

    dt = (dtype or "").lower()
    # float storage + non-binary content → continuous measurement,
    # even when few unique values (e.g. [1.5, 2.5, 3.5, 4.5])
    if "float" in dt:
        if uniq and uniq <= {"0", "1"}:
            return BINARY
        return CONTINUOUS

    if unique_values is not None:
        if unique_values <= 2:
            return BINARY if unique_values == 2 else NOMINAL
        if unique_values <= 8:
            # ordered integer-like values → ordinal; otherwise nominal
            if uniq and uniq <= ORDINAL_LEVELS:
                return ORDINAL
            return NOMINAL
        if unique_values <= 20:
            return NOMINAL

    if "int" in dt:
        return COUNT
    if "bool" in dt:
        return BINARY
    if "object" in dt or "str" in dt or "category" in dt:
        return NOMINAL
    return CONTINUOUS
