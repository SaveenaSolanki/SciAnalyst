"""Module 12 — Statistical Guardrail Engine.

Detects and warns about design violations (§28): pseudoreplication,
technical-vs-biological replicates, tiny samples, sparse tables,
unbalanced groups, confounding, data leakage, dichotomization,
causal overreach, multiple testing.
"""
from __future__ import annotations

from typing import Any

from .design import StatisticalDesign, GOAL_ASSOCIATION


def run_guardrails(d: StatisticalDesign) -> list[str]:
    """Return a list of warnings (empty when nothing to flag)."""
    warnings: list[str] = []

    # --- pseudoreplication / experimental unit (§15, §16) -------------------
    if d.n_biological and d.n_technical and d.sample_size_total:
        if d.sample_size_total > 3 * d.n_biological and not d.clustered_structure:
            warnings.append(
                f"Pseudoreplication risk: {d.sample_size_total} measurements from "
                f"only {d.n_biological} experimental units. The experimental unit — "
                f"not the raw measurement count — determines inferential n. Either "
                f"aggregate technical replicates or use a hierarchical/mixed model.")
    if d.n_biological and not d.n_technical and d.sample_size_total:
        if d.sample_size_total > 2 * d.n_biological:
            warnings.append(
                f"Pseudoreplication risk: {d.sample_size_total} measurements from only "
                f"{d.n_biological} experimental units — the excess measurements appear to "
                f"be technical replicates. The experimental unit determines inferential n; "
                f"aggregate technical replicates or use a hierarchical/mixed model.")

    # --- small samples ------------------------------------------------------
    if d.sample_size_total is not None:
        if d.sample_size_total < 6:
            warnings.append(f"Very small total sample size (n={d.sample_size_total}); "
                            "tests will have low power — consider exact/permutation "
                            "methods and report CIs.")
        elif d.sample_size_total < 20:
            warnings.append(f"Small sample (n={d.sample_size_total}); prefer exact or "
                            "permutation/bootstrapped inference where assumptions are doubtful.")
        if d.number_of_groups and d.sample_size_by_group:
            small = [k for k, v in d.sample_size_by_group.items()
                     if isinstance(v, (int, float)) and v < 5]
            if small:
                warnings.append(f"Groups with very small n: {small}. Results will be "
                                "unstable; consider exact methods.")
    if d.sample_size_by_group and d.number_of_groups and d.number_of_groups > 1:
        ns = [v for v in d.sample_size_by_group.values() if isinstance(v, (int, float))]
        if len(ns) > 1 and max(ns) > 3 * min(ns):
            d.unbalanced = True
            warnings.append("Highly unbalanced group sizes — Welch-based methods "
                            "(Welch t / Welch ANOVA) are preferred.")

    # --- sparse tables ------------------------------------------------------
    if d.expected_cell_counts == "sparse":
        warnings.append("Sparse contingency table — use exact methods (Fisher's "
                        "exact / Monte-Carlo χ²) instead of asymptotic χ².")

    # --- confounding --------------------------------------------------------
    if d.confounders and not d.covariates:
        warnings.append("Confounders were identified but are not included as "
                        "covariates in the model — adjust or interpret as confounded.")
    if d.study_design in ("observational", "cross_sectional", "case_control") and \
       not d.confounders and d.number_of_predictors:
        warnings.append("Observational design — association ≠ causation; consider "
                        "unmeasured confounding.")

    # --- causality (§29) ----------------------------------------------------
    if d.inferential_goal == GOAL_ASSOCIATION:
        warnings.append("Correlation/association does not establish causation; use "
                        "'associated with' / 'correlated with' language unless the "
                        "design is a randomized experiment.")

    # --- repeated observations treated as independent ------------------------
    if d.repeated_measures and d.independent_or_paired != "repeated":
        warnings.append("Repeated measurements detected — do NOT analyze them as "
                        "independent observations; use paired/repeated/mixed methods.")

    # --- zero variance / constant variables ----------------------------------
    if d.zero_variance_variables:
        warnings.append(f"Constant (zero-variance) variables: "
                        f"{d.zero_variance_variables} — exclude from modelling.")

    # --- missing data (§23) --------------------------------------------------
    if d.missing_percentage is not None and d.missing_percentage > 20:
        warnings.append(f"High missingness ({d.missing_percentage:.0f}%) — do not "
                        "silently complete-case; consider multiple imputation or "
                        "likelihood-based methods and state the MCAR/MAR/MNAR assumption.")

    # --- multiple testing (§19) ----------------------------------------------
    if d.multiple_testing_context == "many" or (d.number_of_hypotheses and d.number_of_hypotheses > 10):
        warnings.append("Many hypotheses are being evaluated — apply FDR (BH) or "
                        "family-wise (Holm/Bonferroni) correction and report q-values.")

    # --- dichotomization -----------------------------------------------------
    if d.predictor_type == "continuous" and d.number_of_groups and d.number_of_groups == 2 and \
       not d.covariates:
        warnings.append("Continuous predictor dichotomized into 2 groups loses "
                        "information; prefer keeping it continuous (regression).")

    # --- post-hoc fishing / subgroup ------------------------------------------
    if d.multiple_testing_context == "family" and not d.number_of_hypotheses:
        warnings.append("Multiple comparisons within a family — plan contrasts "
                        "a priori or correct for multiplicity.")

    return warnings
