"""SciAnalyst statistics module — decision trees, test catalog, examples.

Built from three reference resources:

* *Methods of Statistical Inference* decision tree (reference PDF)
* *Real Statistics Using Excel — Examples Workbook (Basics)* by
  Charles Zaiontz (27 January 2022) — example datasets & verified values
* *Decision Tree: Inferential Statistics* by Alexis Grosofsky, Ph.D.,
  Beloit College (revised 1/09) — compact univariate tree

Submodules:
- :mod:`trees` — executable decision trees + :func:`recommend_inference`
- :mod:`examples` — curated datasets & verified statistical functions
"""
from __future__ import annotations

from .trees import (
    INFERENCE_TREE,
    UNIVARIATE_TREE,
    TestLeaf,
    QuestionNode,
    walk,
    recommend_inference,
    describe_test,
    tree_to_dict,
)
from .examples import (
    # datasets
    DATA1, DATA2, DATA3, DATA4, DATA5, DATA_VAR, SCORES_DESC, SCORES_SKEW,
    BRAND_A, BRAND_B, BRAND_C, FREQ_DATA, HIST_SCORES,
    ROC_DOSAGE_LIVES, ROC_DOSAGE_DIES,
    OUTLIER_NORMAL, OUTLIER_SYMMETRIC, OUTLIER_SKEWED,
    MEST_DATA, WINSOR_DATA, DIVERSITY_1, DIVERSITY_1B, DIVERSITY_2,
    DIVERSITY_2B, RANK_SCORES, WEIGHTED_S, WEIGHTED_W, WEIGHTED_MEAN_S,
    MULTIPLE_PVALS, POWER_TABLE, CHART_SE, HD_DATA, GAMMA_TARGETS,
    # functions
    percentile_inc, percentile_exc, percentrank_inc, percentrank_exc,
    summary_stats, frequency_table_stats, weighted_mean, weighted_median,
    geomean, harmean,
    shannon_index, brillouin_index, simpson_index, diversity_summary,
    roc_auc_from_counts, auc_hanley_mcneil_se, classification_accuracy,
    mean_sd_fences, trimmed_mean, winsorized_mean, huber_m_estimator,
    tukey_biweight, harrell_davis_quantile,
    power_t_test_n,
    bonferroni_alpha, sidak_alpha, benjamini_hochberg, benjamini_yekutieli,
    holm_bonferroni, hochberg, multiple_testing_summary,
    gamma_fn,
)

__all__ = [
    "INFERENCE_TREE", "UNIVARIATE_TREE", "TestLeaf", "QuestionNode",
    "walk", "recommend_inference", "describe_test", "tree_to_dict",
    "DATA1", "DATA2", "DATA3", "DATA4", "DATA5", "DATA_VAR", "SCORES_DESC", "SCORES_SKEW",
    "BRAND_A", "BRAND_B", "BRAND_C", "FREQ_DATA", "HIST_SCORES",
    "ROC_DOSAGE_LIVES", "ROC_DOSAGE_DIES",
    "OUTLIER_NORMAL", "OUTLIER_SYMMETRIC", "OUTLIER_SKEWED",
    "MEST_DATA", "WINSOR_DATA", "DIVERSITY_1", "DIVERSITY_1B", "DIVERSITY_2",
    "DIVERSITY_2B", "RANK_SCORES", "WEIGHTED_S", "WEIGHTED_W", "WEIGHTED_MEAN_S",
    "MULTIPLE_PVALS", "POWER_TABLE", "CHART_SE", "HD_DATA", "GAMMA_TARGETS",
    "percentile_inc", "percentile_exc", "percentrank_inc", "percentrank_exc",
    "summary_stats", "frequency_table_stats", "weighted_mean", "weighted_median",
    "geomean", "harmean",
    "shannon_index", "brillouin_index", "simpson_index", "diversity_summary",
    "roc_auc_from_counts", "auc_hanley_mcneil_se", "classification_accuracy",
    "mean_sd_fences", "trimmed_mean", "winsorized_mean", "huber_m_estimator",
    "tukey_biweight", "harrell_davis_quantile",
    "power_t_test_n",
    "bonferroni_alpha", "sidak_alpha", "benjamini_hochberg", "benjamini_yekutieli",
    "holm_bonferroni", "hochberg", "multiple_testing_summary",
    "gamma_fn",
]
