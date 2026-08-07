/* Decision trees serialised from scianalyst.scistats (Python module).
   Regenerate with:
     python -c "from scianalyst.scistats import tree_to_dict; import json; ..."
   Sources:
   - INFERENCE_TREE: "Methods of Statistical Inference" decision tree (reference PDF)
   - UNIVARIATE_TREE: "Decision Tree: Inferential Statistics",
     Alexis Grosofsky, Ph.D., Beloit College (revised 1/09)
*/
const INFERENCE_TREE = {
 "name": "Methods of Statistical Inference",
 "source": "METHODS OF STATISTICAL INFERENCE.pdf (reference decision tree; page numbers follow the BMJ 'Statistics at Square One' style)",
 "start": "start",
 "nodes": {
  "start": {
   "id": "start",
   "question": "How many variables of interest?",
   "options": [
    {
     "label": "One",
     "next": "one_variable"
    },
    {
     "label": "Two (relationship)",
     "next": "relationship"
    },
    {
     "label": "More than two",
     "next": "multivar"
    }
   ],
   "hint": "Count the response/outcome variables you are testing.",
   "leaf": false
  },
  "one_variable": {
   "id": "one_variable",
   "question": "Is this a one-sample problem?",
   "options": [
    {
     "label": "Yes",
     "next": "one_sample"
    },
    {
     "label": "No (two samples)",
     "next": "two_sample"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "one_sample": {
   "id": "one_sample",
   "question": "Is the underlying distribution normal, or can the central-limit theorem be assumed to hold?",
   "options": [
    {
     "label": "Yes",
     "next": "one_normal"
    },
    {
     "label": "No — binomial",
     "next": "one_binom_leaf"
    },
    {
     "label": "No — Poisson",
     "next": "one_poisson_leaf"
    },
    {
     "label": "No — other",
     "next": "nonparam_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "one_normal": {
   "id": "one_normal",
   "question": "Is the population variance known?",
   "options": [
    {
     "label": "Yes",
     "next": "one_z_leaf"
    },
    {
     "label": "No",
     "next": "one_t_leaf"
    }
   ],
   "hint": "Also consider the one-sample χ² test for variances (pp. 246-247).",
   "leaf": false
  },
  "one_approx": {
   "id": "one_approx",
   "question": "Is the normal approximation valid?",
   "options": [
    {
     "label": "Yes",
     "next": "normal_theory_leaf"
    },
    {
     "label": "No",
     "next": "exact_methods_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_sample": {
   "id": "two_sample",
   "question": "Are the samples independent?",
   "options": [
    {
     "label": "Yes",
     "next": "two_independent"
    },
    {
     "label": "No (paired/matched)",
     "next": "paired_t_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_independent": {
   "id": "two_independent",
   "question": "Are the variances of the two samples significantly different? (F test, p. 288)",
   "options": [
    {
     "label": "No — variances equal",
     "next": "two_t_equal_leaf"
    },
    {
     "label": "Yes — variances unequal",
     "next": "two_t_unequal_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_dist": {
   "id": "two_dist",
   "question": "Is the underlying distribution normal, or can the CLT be assumed to hold?",
   "options": [
    {
     "label": "Yes",
     "next": "two_normal"
    },
    {
     "label": "No — binomial proportions",
     "next": "two_binom"
    },
    {
     "label": "No — person-time data",
     "next": "person_time_leaf"
    },
    {
     "label": "No — other",
     "next": "nonparam_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_normal": {
   "id": "two_normal",
   "question": "What kind of inference is needed?",
   "options": [
    {
     "label": "Inferences about means",
     "next": "two_means"
    },
    {
     "label": "Inferences about variances",
     "next": "two_f_var_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_means": {
   "id": "two_means",
   "question": "Are the samples independent?",
   "options": [
    {
     "label": "Yes",
     "next": "two_means_indep"
    },
    {
     "label": "No",
     "next": "mcnemar_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_means_indep": {
   "id": "two_means_indep",
   "question": "Are all expected values ≥ 5?",
   "options": [
    {
     "label": "Yes",
     "next": "chisq_indep_leaf"
    },
    {
     "label": "No",
     "next": "fisher_exact_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_binom": {
   "id": "two_binom",
   "question": "Are the samples independent?",
   "options": [
    {
     "label": "Yes",
     "next": "two_binom_indep"
    },
    {
     "label": "No",
     "next": "mcnemar_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_binom_indep": {
   "id": "two_binom_indep",
   "question": "Are all expected values ≥ 5?",
   "options": [
    {
     "label": "Yes",
     "next": "chisq_indep_leaf"
    },
    {
     "label": "No",
     "next": "fisher_exact_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "relationship": {
   "id": "relationship",
   "question": "What are the variable types?",
   "options": [
    {
     "label": "Both continuous",
     "next": "both_cont"
    },
    {
     "label": "One continuous, one categorical",
     "next": "anova_entry"
    },
    {
     "label": "Both categorical",
     "next": "both_cat"
    },
    {
     "label": "Both ordinal",
     "next": "rank_corr_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "both_cont": {
   "id": "both_cont",
   "question": "What is the goal?",
   "options": [
    {
     "label": "Predict one variable from another",
     "next": "simple_lin_leaf"
    },
    {
     "label": "Study correlation",
     "next": "corr_choice"
    },
    {
     "label": "Time of events is important",
     "next": "survival_entry"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "corr_choice": {
   "id": "corr_choice",
   "question": "Are both variables normally distributed?",
   "options": [
    {
     "label": "Yes",
     "next": "pearson_leaf"
    },
    {
     "label": "No",
     "next": "rank_corr_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "anova_entry": {
   "id": "anova_entry",
   "question": "Is the outcome variable normal (or CLT)?",
   "options": [
    {
     "label": "Yes",
     "next": "anova_normal"
    },
    {
     "label": "No",
     "next": "kruskal_wallis_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "anova_normal": {
   "id": "anova_normal",
   "question": "How many ways can the categorical variable be classified?",
   "options": [
    {
     "label": "1",
     "next": "anova_1way_leaf"
    },
    {
     "label": "2",
     "next": "anova_2way_leaf"
    },
    {
     "label": "More than 2",
     "next": "anova_higher_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "anova_cov": {
   "id": "anova_cov",
   "question": "Are there covariates to be controlled for?",
   "options": [
    {
     "label": "No",
     "next": "anova_1way_leaf"
    },
    {
     "label": "Yes",
     "next": "ancova_1way_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "both_cat": {
   "id": "both_cat",
   "question": "Are you interested in association or reproducibility?",
   "options": [
    {
     "label": "Association",
     "next": "cat_assoc"
    },
    {
     "label": "Reproducibility",
     "next": "kappa_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "cat_assoc": {
   "id": "cat_assoc",
   "question": "What is the contingency-table structure?",
   "options": [
    {
     "label": "2×2 table",
     "next": "chisq_2x2"
    },
    {
     "label": "2×k table (ordered exposure)",
     "next": "chisq_2k"
    },
    {
     "label": "R×C table (R>2, C>2)",
     "next": "chisq_rc_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "multivar": {
   "id": "multivar",
   "question": "Is the outcome variable continuous or binary?",
   "options": [
    {
     "label": "Continuous",
     "next": "mult_regr_leaf"
    },
    {
     "label": "Binary",
     "next": "logistic_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "survival_entry": {
   "id": "survival_entry",
   "question": "Is this a one-sample or two-sample problem?",
   "options": [
    {
     "label": "One-sample",
     "next": "one_incidence_leaf"
    },
    {
     "label": "Two-sample",
     "next": "incidence_two"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "incidence_two": {
   "id": "incidence_two",
   "question": "Do incidence rates remain constant over time?",
   "options": [
    {
     "label": "Yes",
     "next": "incidence_compare"
    },
    {
     "label": "No",
     "next": "survival_curves"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "incidence_compare": {
   "id": "incidence_compare",
   "question": "What is the comparison structure?",
   "options": [
    {
     "label": "Two exposure groups",
     "next": "two_incidence_leaf"
    },
    {
     "label": "Trend over more than two exposure groups",
     "next": "incidence_trend_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "survival_curves": {
   "id": "survival_curves",
   "question": "What is the question?",
   "options": [
    {
     "label": "Compare survival curves of two groups (limited covariate control)",
     "next": "logrank_leaf"
    },
    {
     "label": "Effects of several risk factors on survival",
     "next": "survival_factors"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "survival_factors": {
   "id": "survival_factors",
   "question": "Are you willing to assume the survival curve follows a Weibull distribution?",
   "options": [
    {
     "label": "Yes",
     "next": "weibull_leaf"
    },
    {
     "label": "No",
     "next": "cox_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "chisq_2x2": {
   "id": "chisq_2x2",
   "question": "Are all expected values ≥ 5?",
   "options": [
    {
     "label": "Yes",
     "next": "chisq_indep_leaf"
    },
    {
     "label": "No",
     "next": "fisher_exact_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "chisq_2k": {
   "id": "chisq_2k",
   "question": "Is confounding present?",
   "options": [
    {
     "label": "No",
     "next": "chisq_trend_leaf"
    },
    {
     "label": "Yes",
     "next": "chisq_trend_mh_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  }
 },
 "leaves": {
  "one_z": {
   "id": "one_z",
   "test": "One-sample z test",
   "family": "one-sample",
   "scipy": "scipy.stats.norm",
   "assumptions": [
    "Normal distribution or CLT holds",
    "Variance is known",
    "Random sample"
   ],
   "effect_size": "Cohen's d",
   "reference": "pp. 228-229",
   "code": "z = (xbar - mu0) / (sigma / sqrt(n)); p = 2*scipy.stats.norm.sf(abs(z))",
   "notes": "",
   "leaf": true
  },
  "one_t": {
   "id": "one_t",
   "test": "One-sample t test",
   "family": "one-sample",
   "scipy": "scipy.stats.ttest_1samp",
   "assumptions": [
    "Normal distribution or CLT holds",
    "Variance unknown (estimated from sample)",
    "Random sample"
   ],
   "effect_size": "Cohen's d",
   "reference": "pp. 224-225",
   "code": "scipy.stats.ttest_1samp(x, popmean=mu0)",
   "notes": "",
   "leaf": true
  },
  "one_chisq_var": {
   "id": "one_chisq_var",
   "test": "One-sample χ² test for variances",
   "family": "one-sample",
   "scipy": "scipy.stats.chi2",
   "assumptions": [
    "Normal distribution (test is very sensitive to non-normality)"
   ],
   "effect_size": "—",
   "reference": "pp. 246-247",
   "code": "chi2 = (n-1) * s2 / sigma0**2; p = 2*scipy.stats.chi2.sf(chi2, df=n-1)",
   "notes": "Caution: this test is very sensitive to non-normality.",
   "leaf": true
  },
  "one_binom": {
   "id": "one_binom",
   "test": "One-sample binomial test",
   "family": "one-sample",
   "scipy": "scipy.stats.binomtest",
   "assumptions": [
    "Binary outcome",
    "Independent observations",
    "Fixed probability under H0"
   ],
   "effect_size": "Risk difference / odds ratio",
   "reference": "pp. 261, 263-264",
   "code": "scipy.stats.binomtest(k, n, p=0.5)",
   "notes": "",
   "leaf": true
  },
  "one_poisson": {
   "id": "one_poisson",
   "test": "One-sample Poisson test",
   "family": "one-sample",
   "scipy": "scipy.stats.poisson",
   "assumptions": [
    "Count data",
    "Events occur independently at a constant rate"
   ],
   "effect_size": "Rate ratio",
   "reference": "p. 261",
   "code": "scipy.stats.poisson.ppf / pmf for exact interval on the rate",
   "notes": "",
   "leaf": true
  },
  "nonparam_general": {
   "id": "nonparam_general",
   "test": "Nonparametric methods (general)",
   "family": "one-sample",
   "scipy": "scipy.stats (sign / wilcoxon / bootstrap)",
   "assumptions": [
    "Does not assume a specific underlying distribution"
   ],
   "effect_size": "Rank-based measures",
   "reference": "pp. 341, 348",
   "code": "scipy.stats.wilcoxon(x)  # one-sample / paired analogue",
   "notes": "Use another underlying distribution or nonparametric methods.",
   "leaf": true
  },
  "exact_methods": {
   "id": "exact_methods",
   "test": "Exact methods (when normal approximation invalid)",
   "family": "one-sample",
   "scipy": "scipy.stats.binomtest / exact Poisson intervals",
   "assumptions": [
    "Small samples where the normal approximation fails"
   ],
   "effect_size": "—",
   "reference": "pp. 250-251",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "normal_theory": {
   "id": "normal_theory",
   "test": "Normal-theory methods",
   "family": "one-sample",
   "scipy": "scipy.stats.norm / t",
   "assumptions": [
    "Normal approximation valid"
   ],
   "effect_size": "—",
   "reference": "p. 253",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "paired_t": {
   "id": "paired_t",
   "test": "Paired t test",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_rel",
   "assumptions": [
    "Paired/matched observations",
    "Normality of differences",
    "Random sample"
   ],
   "effect_size": "Cohen's d (paired)",
   "reference": "p. 282",
   "code": "scipy.stats.ttest_rel(before, after)",
   "notes": "",
   "leaf": true
  },
  "two_t_equal": {
   "id": "two_t_equal",
   "test": "Two-sample t test with equal variances",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind(equal_var=True)",
   "assumptions": [
    "Independent samples",
    "Normality or CLT",
    "Equal variances (F test not significant)"
   ],
   "effect_size": "Cohen's d",
   "reference": "p. 288",
   "code": "scipy.stats.ttest_ind(g1, g2, equal_var=True)",
   "notes": "",
   "leaf": true
  },
  "two_t_unequal": {
   "id": "two_t_unequal",
   "test": "Two-sample t test with unequal variances (Welch)",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind(equal_var=False)",
   "assumptions": [
    "Independent samples",
    "Normality or CLT",
    "Unequal variances (F test significant)"
   ],
   "effect_size": "Cohen's d (Welch)",
   "reference": "p. 299",
   "code": "scipy.stats.ttest_ind(g1, g2, equal_var=False)",
   "notes": "",
   "leaf": true
  },
  "two_f_var": {
   "id": "two_f_var",
   "test": "Two-sample F test to compare variances",
   "family": "two-sample",
   "scipy": "scipy.stats.f / scipy.stats.levene",
   "assumptions": [
    "Normality",
    "Independent samples"
   ],
   "effect_size": "Variance ratio",
   "reference": "p. 295",
   "code": "F = s1**2 / s2**2; p = 2*scipy.stats.f.sf(F, dfn, dfd)",
   "notes": "Caution: F test is very sensitive to non-normality; prefer Levene's test.",
   "leaf": true
  },
  "mcnemar": {
   "id": "mcnemar",
   "test": "McNemar's test",
   "family": "two-sample",
   "scipy": "scipy.stats (chi2 based)",
   "assumptions": [
    "Paired binary outcomes",
    "Dependent samples"
   ],
   "effect_size": "Odds ratio (paired)",
   "reference": "pp. 397, 399",
   "code": "mcnemar  # via scipy.stats.contingency or statsmodels",
   "notes": "",
   "leaf": true
  },
  "fisher_exact": {
   "id": "fisher_exact",
   "test": "Fisher's exact test",
   "family": "two-sample",
   "scipy": "scipy.stats.fisher_exact",
   "assumptions": [
    "2×2 table",
    "Independent samples",
    "Small expected counts (<5)"
   ],
   "effect_size": "Odds ratio",
   "reference": "p. 391",
   "code": "scipy.stats.fisher_exact(table)",
   "notes": "",
   "leaf": true
  },
  "chisq_indep": {
   "id": "chisq_indep",
   "test": "χ² test of independence (contingency table)",
   "family": "two-sample",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Expected count ≥ 5 in each cell",
    "Independent observations",
    "Random sampling"
   ],
   "effect_size": "Cramér's V",
   "reference": "pp. 382, 415",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "person_time": {
   "id": "person_time",
   "test": "Person-time / incidence-rate methods",
   "family": "two-sample",
   "scipy": "scipy.stats.poisson / rate tests",
   "assumptions": [
    "Rates over person-time follow Poisson process"
   ],
   "effect_size": "Rate ratio",
   "reference": "p. 354",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "anova_1way": {
   "id": "anova_1way",
   "test": "One-way ANOVA",
   "family": "k-sample",
   "scipy": "scipy.stats.f_oneway",
   "assumptions": [
    "Independent groups",
    "Normality or CLT",
    "Homogeneity of variance"
   ],
   "effect_size": "η² (eta-squared)",
   "reference": "pp. 552-579",
   "code": "scipy.stats.f_oneway(*groups)",
   "notes": "",
   "leaf": true
  },
  "anova_2way": {
   "id": "anova_2way",
   "test": "Two-way ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels.formula.api.ols + anova_lm",
   "assumptions": [
    "Independent observations",
    "Normality",
    "Homogeneity of variance",
    "No interaction misspecification"
   ],
   "effect_size": "Partial η²",
   "reference": "p. 596",
   "code": "smf.ols('y ~ C(a) + C(b) + C(a):C(b)', data).fit()",
   "notes": "",
   "leaf": true
  },
  "anova_higher": {
   "id": "anova_higher",
   "test": "Higher-way ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols with higher-order factors",
   "assumptions": [
    "Independence",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "Partial η²",
   "reference": "pp. 596, 605",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "ancova_1way": {
   "id": "ancova_1way",
   "test": "One-way ANCOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols with covariates",
   "assumptions": [
    "Normality",
    "Homogeneity of regression slopes",
    "Linear relationship with covariate"
   ],
   "effect_size": "Partial η²",
   "reference": "pp. 594-596",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "ancova_2way": {
   "id": "ancova_2way",
   "test": "Two-way ANCOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols with factors + covariates",
   "assumptions": [
    "Normality",
    "Homogeneity of regression slopes"
   ],
   "effect_size": "Partial η²",
   "reference": "pp. 594-596",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "kruskal_wallis": {
   "id": "kruskal_wallis",
   "test": "Kruskal-Wallis test",
   "family": "k-sample",
   "scipy": "scipy.stats.kruskal",
   "assumptions": [
    "Independent groups",
    "Ordinal or continuous outcome",
    "Same-shaped distributions"
   ],
   "effect_size": "ε² (epsilon-squared)",
   "reference": "pp. 596-598",
   "code": "scipy.stats.kruskal(*groups)",
   "notes": "",
   "leaf": true
  },
  "pearson": {
   "id": "pearson",
   "test": "Pearson correlation",
   "family": "association",
   "scipy": "scipy.stats.pearsonr",
   "assumptions": [
    "Both variables continuous and bivariate normal",
    "Linear relationship",
    "No influential outliers"
   ],
   "effect_size": "r (with 95% CI)",
   "reference": "pp. 487, 491",
   "code": "scipy.stats.pearsonr(x, y)",
   "notes": "",
   "leaf": true
  },
  "rank_corr": {
   "id": "rank_corr",
   "test": "Rank correlation (Spearman)",
   "family": "association",
   "scipy": "scipy.stats.spearmanr",
   "assumptions": [
    "Both variables ordinal or continuous but not normal",
    "Monotonic relationship"
   ],
   "effect_size": "ρ (rho)",
   "reference": "pp. 529-530",
   "code": "scipy.stats.spearmanr(x, y)",
   "notes": "",
   "leaf": true
  },
  "simple_lin": {
   "id": "simple_lin",
   "test": "Simple linear regression",
   "family": "regression",
   "scipy": "scipy.stats.linregress",
   "assumptions": [
    "Linear relationship",
    "Independence of errors",
    "Homoscedasticity",
    "Normality of residuals"
   ],
   "effect_size": "R², slope, Pearson r",
   "reference": "pp. 463, 468",
   "code": "scipy.stats.linregress(x, y)",
   "notes": "",
   "leaf": true
  },
  "mult_regr": {
   "id": "mult_regr",
   "test": "Multiple regression methods",
   "family": "regression",
   "scipy": "statsmodels.OLS",
   "assumptions": [
    "Linear relationship",
    "Independence of errors",
    "Homoscedasticity",
    "No severe multicollinearity"
   ],
   "effect_size": "R², partial slopes",
   "reference": "pp. 502-519",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "logistic": {
   "id": "logistic",
   "test": "Multiple logistic regression",
   "family": "regression",
   "scipy": "statsmodels.Logit",
   "assumptions": [
    "Binary outcome",
    "Independence",
    "Linearity of log-odds for continuous predictors"
   ],
   "effect_size": "Odds ratios",
   "reference": "p. 674",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "kappa": {
   "id": "kappa",
   "test": "Kappa statistic (reproducibility)",
   "family": "association",
   "scipy": "sklearn.metrics.cohen_kappa_score",
   "assumptions": [
    "Categorical ratings from two raters"
   ],
   "effect_size": "Cohen's κ",
   "reference": "p. 432",
   "code": "sklearn.metrics.cohen_kappa_score(r1, r2)",
   "notes": "",
   "leaf": true
  },
  "chisq_rc": {
   "id": "chisq_rc",
   "test": "χ² test for R×C tables",
   "family": "categorical",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Expected count ≥ 5 in each cell",
    "Independent observations"
   ],
   "effect_size": "Cramér's V",
   "reference": "p. 415",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "chisq_trend": {
   "id": "chisq_trend",
   "test": "χ² test for trend over k binomial proportions",
   "family": "categorical",
   "scipy": "statsmodels.stats.proportion (trend) / Mantel extension",
   "assumptions": [
    "Ordered exposure groups",
    "No confounding (else Mantel-Haenszel)"
   ],
   "effect_size": "Mantel-Haenszel odds ratio",
   "reference": "pp. 418, 670",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "chisq_het": {
   "id": "chisq_het",
   "test": "χ² test for heterogeneity (2×k tables)",
   "family": "categorical",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Independent samples",
    "Expected counts adequate"
   ],
   "effect_size": "Cramér's V",
   "reference": "p. 415",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "one_incidence": {
   "id": "one_incidence",
   "test": "One-sample test for incidence rates",
   "family": "survival",
   "scipy": "scipy.stats.poisson",
   "assumptions": [
    "Events follow Poisson process",
    "Constant rate under H0"
   ],
   "effect_size": "Rate ratio",
   "reference": "pp. 779-780",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "two_incidence": {
   "id": "two_incidence",
   "test": "Two-sample test for comparison of incidence rates",
   "family": "survival",
   "scipy": "rate comparison (Poisson / exact)",
   "assumptions": [
    "Rates constant over time",
    "No confounding (else stratified person-time)"
   ],
   "effect_size": "Rate ratio",
   "reference": "pp. 783, 786, 794",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "incidence_trend": {
   "id": "incidence_trend",
   "test": "Test of trend over exposure groups (incidence)",
   "family": "survival",
   "scipy": "trend test for rates",
   "assumptions": [
    "Ordered exposure groups",
    "Constant rates"
   ],
   "effect_size": "Rate ratio per step",
   "reference": "p. 806",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "logrank": {
   "id": "logrank",
   "test": "Log-rank test",
   "family": "survival",
   "scipy": "lifelines.statistics.logrank_test",
   "assumptions": [
    "Independent censoring",
    "Proportional hazards (roughly)",
    "2 groups with limited covariate control"
   ],
   "effect_size": "Hazard ratio",
   "reference": "p. 821",
   "code": "lifelines.statistics.logrank_test(t, e, groups)",
   "notes": "",
   "leaf": true
  },
  "cox": {
   "id": "cox",
   "test": "Cox proportional-hazards model",
   "family": "survival",
   "scipy": "lifelines.CoxPHFitter",
   "assumptions": [
    "Proportional hazards (check Schoenfeld residuals)",
    "Independent censoring"
   ],
   "effect_size": "Adjusted hazard ratios",
   "reference": "p. 825",
   "code": "lifelines.CoxPHFitter().fit(df, duration_col='t', event_col='e')",
   "notes": "",
   "leaf": true
  },
  "weibull": {
   "id": "weibull",
   "test": "Parametric survival (Weibull)",
   "family": "survival",
   "scipy": "lifelines.WeibullFitter",
   "assumptions": [
    "Survival curve follows a Weibull distribution"
   ],
   "effect_size": "Weibull scale/shape",
   "reference": "pp. 847-854",
   "code": "lifelines.WeibullFitter().fit(t, e)",
   "notes": "",
   "leaf": true
  },
  "one_binom_leaf": {
   "id": "one_binom",
   "test": "One-sample binomial test",
   "family": "one-sample",
   "scipy": "scipy.stats.binomtest",
   "assumptions": [
    "Binary outcome",
    "Independent observations",
    "Fixed probability under H0"
   ],
   "effect_size": "Risk difference / odds ratio",
   "reference": "pp. 261, 263-264",
   "code": "scipy.stats.binomtest(k, n, p=0.5)",
   "notes": "",
   "leaf": true
  },
  "one_poisson_leaf": {
   "id": "one_poisson",
   "test": "One-sample Poisson test",
   "family": "one-sample",
   "scipy": "scipy.stats.poisson",
   "assumptions": [
    "Count data",
    "Events occur independently at a constant rate"
   ],
   "effect_size": "Rate ratio",
   "reference": "p. 261",
   "code": "scipy.stats.poisson.ppf / pmf for exact interval on the rate",
   "notes": "",
   "leaf": true
  },
  "nonparam_leaf": {
   "id": "nonparam_general",
   "test": "Nonparametric methods (general)",
   "family": "one-sample",
   "scipy": "scipy.stats (sign / wilcoxon / bootstrap)",
   "assumptions": [
    "Does not assume a specific underlying distribution"
   ],
   "effect_size": "Rank-based measures",
   "reference": "pp. 341, 348",
   "code": "scipy.stats.wilcoxon(x)  # one-sample / paired analogue",
   "notes": "Use another underlying distribution or nonparametric methods.",
   "leaf": true
  },
  "normal_theory_leaf": {
   "id": "normal_theory",
   "test": "Normal-theory methods",
   "family": "one-sample",
   "scipy": "scipy.stats.norm / t",
   "assumptions": [
    "Normal approximation valid"
   ],
   "effect_size": "—",
   "reference": "p. 253",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "exact_methods_leaf": {
   "id": "exact_methods",
   "test": "Exact methods (when normal approximation invalid)",
   "family": "one-sample",
   "scipy": "scipy.stats.binomtest / exact Poisson intervals",
   "assumptions": [
    "Small samples where the normal approximation fails"
   ],
   "effect_size": "—",
   "reference": "pp. 250-251",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "chisq_trend_mh_leaf": {
   "id": "chisq_trend_mh",
   "test": "Mantel-Haenszel test (trend with confounding)",
   "family": "categorical",
   "scipy": "statsmodels / Mantel extension",
   "assumptions": [
    "Confounding present — adjust by stratification"
   ],
   "effect_size": "Mantel-Haenszel odds ratio",
   "reference": "pp. 418, 670",
   "code": "mantel_haenszel  # stratified 2×2 tables",
   "notes": "",
   "leaf": true
  },
  "one_z_leaf": {
   "id": "one_z",
   "test": "One-sample z test",
   "family": "one-sample",
   "scipy": "scipy.stats.norm",
   "assumptions": [
    "Normal distribution or CLT holds",
    "Variance is known",
    "Random sample"
   ],
   "effect_size": "Cohen's d",
   "reference": "pp. 228-229",
   "code": "z = (xbar - mu0) / (sigma / sqrt(n)); p = 2*scipy.stats.norm.sf(abs(z))",
   "notes": "",
   "leaf": true
  },
  "one_t_leaf": {
   "id": "one_t",
   "test": "One-sample t test",
   "family": "one-sample",
   "scipy": "scipy.stats.ttest_1samp",
   "assumptions": [
    "Normal distribution or CLT holds",
    "Variance unknown (estimated from sample)",
    "Random sample"
   ],
   "effect_size": "Cohen's d",
   "reference": "pp. 224-225",
   "code": "scipy.stats.ttest_1samp(x, popmean=mu0)",
   "notes": "",
   "leaf": true
  },
  "paired_t_leaf": {
   "id": "paired_t",
   "test": "Paired t test",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_rel",
   "assumptions": [
    "Paired/matched observations",
    "Normality of differences",
    "Random sample"
   ],
   "effect_size": "Cohen's d (paired)",
   "reference": "p. 282",
   "code": "scipy.stats.ttest_rel(before, after)",
   "notes": "",
   "leaf": true
  },
  "two_t_equal_leaf": {
   "id": "two_t_equal",
   "test": "Two-sample t test with equal variances",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind(equal_var=True)",
   "assumptions": [
    "Independent samples",
    "Normality or CLT",
    "Equal variances (F test not significant)"
   ],
   "effect_size": "Cohen's d",
   "reference": "p. 288",
   "code": "scipy.stats.ttest_ind(g1, g2, equal_var=True)",
   "notes": "",
   "leaf": true
  },
  "two_t_unequal_leaf": {
   "id": "two_t_unequal",
   "test": "Two-sample t test with unequal variances (Welch)",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind(equal_var=False)",
   "assumptions": [
    "Independent samples",
    "Normality or CLT",
    "Unequal variances (F test significant)"
   ],
   "effect_size": "Cohen's d (Welch)",
   "reference": "p. 299",
   "code": "scipy.stats.ttest_ind(g1, g2, equal_var=False)",
   "notes": "",
   "leaf": true
  },
  "person_time_leaf": {
   "id": "person_time",
   "test": "Person-time / incidence-rate methods",
   "family": "two-sample",
   "scipy": "scipy.stats.poisson / rate tests",
   "assumptions": [
    "Rates over person-time follow Poisson process"
   ],
   "effect_size": "Rate ratio",
   "reference": "p. 354",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "two_f_var_leaf": {
   "id": "two_f_var",
   "test": "Two-sample F test to compare variances",
   "family": "two-sample",
   "scipy": "scipy.stats.f / scipy.stats.levene",
   "assumptions": [
    "Normality",
    "Independent samples"
   ],
   "effect_size": "Variance ratio",
   "reference": "p. 295",
   "code": "F = s1**2 / s2**2; p = 2*scipy.stats.f.sf(F, dfn, dfd)",
   "notes": "Caution: F test is very sensitive to non-normality; prefer Levene's test.",
   "leaf": true
  },
  "mcnemar_leaf": {
   "id": "mcnemar",
   "test": "McNemar's test",
   "family": "two-sample",
   "scipy": "scipy.stats (chi2 based)",
   "assumptions": [
    "Paired binary outcomes",
    "Dependent samples"
   ],
   "effect_size": "Odds ratio (paired)",
   "reference": "pp. 397, 399",
   "code": "mcnemar  # via scipy.stats.contingency or statsmodels",
   "notes": "",
   "leaf": true
  },
  "chisq_indep_leaf": {
   "id": "chisq_indep",
   "test": "χ² test of independence (contingency table)",
   "family": "two-sample",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Expected count ≥ 5 in each cell",
    "Independent observations",
    "Random sampling"
   ],
   "effect_size": "Cramér's V",
   "reference": "pp. 382, 415",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "fisher_exact_leaf": {
   "id": "fisher_exact",
   "test": "Fisher's exact test",
   "family": "two-sample",
   "scipy": "scipy.stats.fisher_exact",
   "assumptions": [
    "2×2 table",
    "Independent samples",
    "Small expected counts (<5)"
   ],
   "effect_size": "Odds ratio",
   "reference": "p. 391",
   "code": "scipy.stats.fisher_exact(table)",
   "notes": "",
   "leaf": true
  },
  "rank_corr_leaf": {
   "id": "rank_corr",
   "test": "Rank correlation (Spearman)",
   "family": "association",
   "scipy": "scipy.stats.spearmanr",
   "assumptions": [
    "Both variables ordinal or continuous but not normal",
    "Monotonic relationship"
   ],
   "effect_size": "ρ (rho)",
   "reference": "pp. 529-530",
   "code": "scipy.stats.spearmanr(x, y)",
   "notes": "",
   "leaf": true
  },
  "simple_lin_leaf": {
   "id": "simple_lin",
   "test": "Simple linear regression",
   "family": "regression",
   "scipy": "scipy.stats.linregress",
   "assumptions": [
    "Linear relationship",
    "Independence of errors",
    "Homoscedasticity",
    "Normality of residuals"
   ],
   "effect_size": "R², slope, Pearson r",
   "reference": "pp. 463, 468",
   "code": "scipy.stats.linregress(x, y)",
   "notes": "",
   "leaf": true
  },
  "pearson_leaf": {
   "id": "pearson",
   "test": "Pearson correlation",
   "family": "association",
   "scipy": "scipy.stats.pearsonr",
   "assumptions": [
    "Both variables continuous and bivariate normal",
    "Linear relationship",
    "No influential outliers"
   ],
   "effect_size": "r (with 95% CI)",
   "reference": "pp. 487, 491",
   "code": "scipy.stats.pearsonr(x, y)",
   "notes": "",
   "leaf": true
  },
  "kruskal_wallis_leaf": {
   "id": "kruskal_wallis",
   "test": "Kruskal-Wallis test",
   "family": "k-sample",
   "scipy": "scipy.stats.kruskal",
   "assumptions": [
    "Independent groups",
    "Ordinal or continuous outcome",
    "Same-shaped distributions"
   ],
   "effect_size": "ε² (epsilon-squared)",
   "reference": "pp. 596-598",
   "code": "scipy.stats.kruskal(*groups)",
   "notes": "",
   "leaf": true
  },
  "anova_1way_leaf": {
   "id": "anova_1way",
   "test": "One-way ANOVA",
   "family": "k-sample",
   "scipy": "scipy.stats.f_oneway",
   "assumptions": [
    "Independent groups",
    "Normality or CLT",
    "Homogeneity of variance"
   ],
   "effect_size": "η² (eta-squared)",
   "reference": "pp. 552-579",
   "code": "scipy.stats.f_oneway(*groups)",
   "notes": "",
   "leaf": true
  },
  "anova_2way_leaf": {
   "id": "anova_2way",
   "test": "Two-way ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels.formula.api.ols + anova_lm",
   "assumptions": [
    "Independent observations",
    "Normality",
    "Homogeneity of variance",
    "No interaction misspecification"
   ],
   "effect_size": "Partial η²",
   "reference": "p. 596",
   "code": "smf.ols('y ~ C(a) + C(b) + C(a):C(b)', data).fit()",
   "notes": "",
   "leaf": true
  },
  "anova_higher_leaf": {
   "id": "anova_higher",
   "test": "Higher-way ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols with higher-order factors",
   "assumptions": [
    "Independence",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "Partial η²",
   "reference": "pp. 596, 605",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "ancova_1way_leaf": {
   "id": "ancova_1way",
   "test": "One-way ANCOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols with covariates",
   "assumptions": [
    "Normality",
    "Homogeneity of regression slopes",
    "Linear relationship with covariate"
   ],
   "effect_size": "Partial η²",
   "reference": "pp. 594-596",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "kappa_leaf": {
   "id": "kappa",
   "test": "Kappa statistic (reproducibility)",
   "family": "association",
   "scipy": "sklearn.metrics.cohen_kappa_score",
   "assumptions": [
    "Categorical ratings from two raters"
   ],
   "effect_size": "Cohen's κ",
   "reference": "p. 432",
   "code": "sklearn.metrics.cohen_kappa_score(r1, r2)",
   "notes": "",
   "leaf": true
  },
  "chisq_rc_leaf": {
   "id": "chisq_rc",
   "test": "χ² test for R×C tables",
   "family": "categorical",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Expected count ≥ 5 in each cell",
    "Independent observations"
   ],
   "effect_size": "Cramér's V",
   "reference": "p. 415",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "mult_regr_leaf": {
   "id": "mult_regr",
   "test": "Multiple regression methods",
   "family": "regression",
   "scipy": "statsmodels.OLS",
   "assumptions": [
    "Linear relationship",
    "Independence of errors",
    "Homoscedasticity",
    "No severe multicollinearity"
   ],
   "effect_size": "R², partial slopes",
   "reference": "pp. 502-519",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "logistic_leaf": {
   "id": "logistic",
   "test": "Multiple logistic regression",
   "family": "regression",
   "scipy": "statsmodels.Logit",
   "assumptions": [
    "Binary outcome",
    "Independence",
    "Linearity of log-odds for continuous predictors"
   ],
   "effect_size": "Odds ratios",
   "reference": "p. 674",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "one_incidence_leaf": {
   "id": "one_incidence",
   "test": "One-sample test for incidence rates",
   "family": "survival",
   "scipy": "scipy.stats.poisson",
   "assumptions": [
    "Events follow Poisson process",
    "Constant rate under H0"
   ],
   "effect_size": "Rate ratio",
   "reference": "pp. 779-780",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "two_incidence_leaf": {
   "id": "two_incidence",
   "test": "Two-sample test for comparison of incidence rates",
   "family": "survival",
   "scipy": "rate comparison (Poisson / exact)",
   "assumptions": [
    "Rates constant over time",
    "No confounding (else stratified person-time)"
   ],
   "effect_size": "Rate ratio",
   "reference": "pp. 783, 786, 794",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "incidence_trend_leaf": {
   "id": "incidence_trend",
   "test": "Test of trend over exposure groups (incidence)",
   "family": "survival",
   "scipy": "trend test for rates",
   "assumptions": [
    "Ordered exposure groups",
    "Constant rates"
   ],
   "effect_size": "Rate ratio per step",
   "reference": "p. 806",
   "code": "",
   "notes": "",
   "leaf": true
  },
  "logrank_leaf": {
   "id": "logrank",
   "test": "Log-rank test",
   "family": "survival",
   "scipy": "lifelines.statistics.logrank_test",
   "assumptions": [
    "Independent censoring",
    "Proportional hazards (roughly)",
    "2 groups with limited covariate control"
   ],
   "effect_size": "Hazard ratio",
   "reference": "p. 821",
   "code": "lifelines.statistics.logrank_test(t, e, groups)",
   "notes": "",
   "leaf": true
  },
  "weibull_leaf": {
   "id": "weibull",
   "test": "Parametric survival (Weibull)",
   "family": "survival",
   "scipy": "lifelines.WeibullFitter",
   "assumptions": [
    "Survival curve follows a Weibull distribution"
   ],
   "effect_size": "Weibull scale/shape",
   "reference": "pp. 847-854",
   "code": "lifelines.WeibullFitter().fit(t, e)",
   "notes": "",
   "leaf": true
  },
  "cox_leaf": {
   "id": "cox",
   "test": "Cox proportional-hazards model",
   "family": "survival",
   "scipy": "lifelines.CoxPHFitter",
   "assumptions": [
    "Proportional hazards (check Schoenfeld residuals)",
    "Independent censoring"
   ],
   "effect_size": "Adjusted hazard ratios",
   "reference": "p. 825",
   "code": "lifelines.CoxPHFitter().fit(df, duration_col='t', event_col='e')",
   "notes": "",
   "leaf": true
  },
  "chisq_trend_leaf": {
   "id": "chisq_trend",
   "test": "χ² test for trend over k binomial proportions",
   "family": "categorical",
   "scipy": "statsmodels.stats.proportion (trend) / Mantel extension",
   "assumptions": [
    "Ordered exposure groups",
    "No confounding (else Mantel-Haenszel)"
   ],
   "effect_size": "Mantel-Haenszel odds ratio",
   "reference": "pp. 418, 670",
   "code": "",
   "notes": "",
   "leaf": true
  }
 }
};
const UNIVARIATE_TREE = {
 "name": "Decision Tree: Inferential Statistics (univariate)",
 "source": "statistical-tests-decision-tree.png — Alexis Grosofsky, Ph.D., Beloit College (revised 1/09)",
 "start": "start",
 "nodes": {
  "start": {
   "id": "start",
   "question": "How many variables?",
   "options": [
    {
     "label": "1 variable",
     "next": "one_var"
    },
    {
     "label": "Relationship between 2 variables",
     "next": "two_var_rel"
    }
   ],
   "hint": "This tree covers univariate techniques; multiple DVs need special techniques (e.g. MANOVA).",
   "leaf": false
  },
  "one_var": {
   "id": "one_var",
   "question": "What is the measurement scale?",
   "options": [
    {
     "label": "Nominal (categorical)",
     "next": "gof_leaf"
    },
    {
     "label": "Ordinal",
     "next": "one_ordinal"
    },
    {
     "label": "Interval / ratio",
     "next": "one_interval"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "one_ordinal": {
   "id": "one_ordinal",
   "question": "What is the question?",
   "options": [
    {
     "label": "Observed vs expected distribution",
     "next": "gof_leaf"
    },
    {
     "label": "Test a single value (nonparametric)",
     "next": "sign_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "one_interval": {
   "id": "one_interval",
   "question": "Is the population variance known?",
   "options": [
    {
     "label": "Yes",
     "next": "ztest_leaf"
    },
    {
     "label": "No",
     "next": "ttest1_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_var_rel": {
   "id": "two_var_rel",
   "question": "What are the variable types?",
   "options": [
    {
     "label": "Both nominal",
     "next": "chisq_ind_leaf"
    },
    {
     "label": "Both ordinal",
     "next": "rank_corr_leaf"
    },
    {
     "label": "One nominal, one interval/ratio",
     "next": "group_compare"
    },
    {
     "label": "Both interval/ratio",
     "next": "corr_choice_uni"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "group_compare": {
   "id": "group_compare",
   "question": "How many levels of the categorical variable?",
   "options": [
    {
     "label": "2 levels",
     "next": "two_levels"
    },
    {
     "label": "3 or more levels",
     "next": "three_levels"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_levels": {
   "id": "two_levels",
   "question": "Are the groups independent (between subjects) or related (within subjects)?",
   "options": [
    {
     "label": "Between subjects (independent)",
     "next": "two_between"
    },
    {
     "label": "Within subjects (dependent)",
     "next": "two_within"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_between": {
   "id": "two_between",
   "question": "Is the outcome interval/ratio and normal?",
   "options": [
    {
     "label": "Yes",
     "next": "ind_t_leaf"
    },
    {
     "label": "No (ordinal/non-normal)",
     "next": "mw_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "two_within": {
   "id": "two_within",
   "question": "Is the outcome interval/ratio and normal?",
   "options": [
    {
     "label": "Yes",
     "next": "dep_t_leaf"
    },
    {
     "label": "No (ordinal/non-normal)",
     "next": "wilcoxon_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "three_levels": {
   "id": "three_levels",
   "question": "Are the groups between or within subjects?",
   "options": [
    {
     "label": "Between subjects",
     "next": "three_between"
    },
    {
     "label": "Within subjects",
     "next": "three_within"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "three_between": {
   "id": "three_between",
   "question": "Is the outcome interval/ratio and normal?",
   "options": [
    {
     "label": "Yes",
     "next": "bw_anova_leaf"
    },
    {
     "label": "No (ordinal/non-normal)",
     "next": "kw_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "three_within": {
   "id": "three_within",
   "question": "Is the outcome interval/ratio and normal?",
   "options": [
    {
     "label": "Yes",
     "next": "ws_anova_leaf"
    },
    {
     "label": "No (ordinal/non-normal)",
     "next": "friedman_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "corr_choice_uni": {
   "id": "corr_choice_uni",
   "question": "Both interval/ratio — are both normally distributed?",
   "options": [
    {
     "label": "Yes",
     "next": "pearson_leaf"
    },
    {
     "label": "No",
     "next": "rank_corr_leaf"
    }
   ],
   "hint": "",
   "leaf": false
  },
  "multi_iv": {
   "id": "multi_iv",
   "question": "How are the independent variables arranged?",
   "options": [
    {
     "label": "All between subjects",
     "next": "two_bw_anova_leaf"
    },
    {
     "label": "All within subjects",
     "next": "two_ws_anova_leaf"
    },
    {
     "label": "Mixed (at least one of each)",
     "next": "mixed_anova_leaf"
    }
   ],
   "hint": "≥2 independent variables (2-way or higher ANOVA).",
   "leaf": false
  }
 },
 "leaves": {
  "gof": {
   "id": "gof",
   "test": "χ² goodness-of-fit test",
   "family": "categorical",
   "scipy": "scipy.stats.chisquare",
   "assumptions": [
    "One categorical variable",
    "Expected counts from theory",
    "Expected ≥ 5 per cell"
   ],
   "effect_size": "Cramér's V / ω",
   "reference": "Grosofsky tree: nominal → 1 variable → observed vs expected",
   "code": "scipy.stats.chisquare(observed, f_exp=expected)",
   "notes": "",
   "leaf": true
  },
  "ztest": {
   "id": "ztest",
   "test": "z-test (single sample)",
   "family": "one-sample",
   "scipy": "scipy.stats.norm",
   "assumptions": [
    "Interval/ratio data",
    "Variance known",
    "Normal distribution"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 1 variable → variance known",
   "code": "z = (xbar - mu0)/(sigma/sqrt(n))",
   "notes": "",
   "leaf": true
  },
  "ttest1": {
   "id": "ttest1",
   "test": "Student's t-test (single sample)",
   "family": "one-sample",
   "scipy": "scipy.stats.ttest_1samp",
   "assumptions": [
    "Interval/ratio data",
    "Variance unknown"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 1 variable → variance unknown",
   "code": "scipy.stats.ttest_1samp(x, popmean=mu0)",
   "notes": "",
   "leaf": true
  },
  "chisq_ind": {
   "id": "chisq_ind",
   "test": "χ² test of independence",
   "family": "categorical",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Two nominal variables",
    "Independent observations",
    "Expected ≥ 5 per cell"
   ],
   "effect_size": "Cramér's V",
   "reference": "Grosofsky tree: nominal → relationship between 2 variables",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "ind_t": {
   "id": "ind_t",
   "test": "Independent-samples t-test",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind",
   "assumptions": [
    "Interval/ratio DV",
    "2 levels (between subjects)",
    "Normality",
    "Homogeneity of variance (or Welch)"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 2 levels → between subjects",
   "code": "scipy.stats.ttest_ind(g1, g2)",
   "notes": "",
   "leaf": true
  },
  "dep_t": {
   "id": "dep_t",
   "test": "Dependent-samples t-test (paired)",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_rel",
   "assumptions": [
    "Interval/ratio DV",
    "2 levels (within subjects)",
    "Normality of differences"
   ],
   "effect_size": "Cohen's d (paired)",
   "reference": "Grosofsky tree: interval/ratio → 2 levels → within subjects",
   "code": "scipy.stats.ttest_rel(before, after)",
   "notes": "",
   "leaf": true
  },
  "mw": {
   "id": "mw",
   "test": "Mann-Whitney U test",
   "family": "two-sample",
   "scipy": "scipy.stats.mannwhitneyu",
   "assumptions": [
    "Ordinal/continuous DV",
    "2 independent groups",
    "Non-normal"
   ],
   "effect_size": "Rank-biserial r",
   "reference": "Grosofsky tree: ordinal → 2 groups → between subjects",
   "code": "scipy.stats.mannwhitneyu(g1, g2)",
   "notes": "",
   "leaf": true
  },
  "wilcoxon": {
   "id": "wilcoxon",
   "test": "Wilcoxon signed-rank test",
   "family": "two-sample",
   "scipy": "scipy.stats.wilcoxon",
   "assumptions": [
    "Ordinal/continuous DV",
    "2 dependent groups",
    "Non-normal differences"
   ],
   "effect_size": "Rank-biserial r",
   "reference": "Grosofsky tree: ordinal → 2 groups → within subjects",
   "code": "scipy.stats.wilcoxon(before, after)",
   "notes": "",
   "leaf": true
  },
  "sign": {
   "id": "sign",
   "test": "Sign test (quick but not very accurate)",
   "family": "two-sample",
   "scipy": "scipy.stats.binomtest",
   "assumptions": [
    "Ordinal/paired data",
    "Non-normal",
    "Quick check"
   ],
   "effect_size": "—",
   "reference": "Grosofsky tree: ordinal → within subjects → quick alternative",
   "code": "scipy.stats.binomtest(k_pos, n_pairs, p=0.5)",
   "notes": "",
   "leaf": true
  },
  "bw_anova": {
   "id": "bw_anova",
   "test": "One-way between-subjects ANOVA",
   "family": "k-sample",
   "scipy": "scipy.stats.f_oneway",
   "assumptions": [
    "Interval/ratio DV",
    "3+ groups between subjects",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "η²",
   "reference": "Grosofsky tree: interval/ratio → 3+ levels → between subjects",
   "code": "scipy.stats.f_oneway(*groups)",
   "notes": "",
   "leaf": true
  },
  "ws_anova": {
   "id": "ws_anova",
   "test": "One-way within-subjects ANOVA (repeated measures)",
   "family": "k-sample",
   "scipy": "statsmodels AnovaRM",
   "assumptions": [
    "Interval/ratio DV",
    "3+ levels within subjects",
    "Sphericity"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: interval/ratio → 3+ levels → within subjects",
   "code": "statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['time']).fit()",
   "notes": "",
   "leaf": true
  },
  "kw": {
   "id": "kw",
   "test": "Kruskal-Wallis test",
   "family": "k-sample",
   "scipy": "scipy.stats.kruskal",
   "assumptions": [
    "Ordinal/continuous DV",
    "3+ independent groups",
    "Non-normal"
   ],
   "effect_size": "ε²",
   "reference": "Grosofsky tree: ordinal → 3+ groups → between subjects",
   "code": "scipy.stats.kruskal(*groups)",
   "notes": "",
   "leaf": true
  },
  "friedman": {
   "id": "friedman",
   "test": "Friedman test",
   "family": "k-sample",
   "scipy": "scipy.stats.friedmanchisquare",
   "assumptions": [
    "Ordinal/continuous DV",
    "3+ related groups",
    "Non-normal"
   ],
   "effect_size": "Kendall's W",
   "reference": "Grosofsky tree: ordinal → 3+ groups → within subjects",
   "code": "scipy.stats.friedmanchisquare(*related_groups)",
   "notes": "",
   "leaf": true
  },
  "two_bw_anova": {
   "id": "two_bw_anova",
   "test": "2-way (or higher) between-subjects ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols + anova_lm",
   "assumptions": [
    "Two+ between-subjects factors",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → all between subjects",
   "code": "smf.ols('y ~ C(a) * C(b)', data).fit()",
   "notes": "",
   "leaf": true
  },
  "two_ws_anova": {
   "id": "two_ws_anova",
   "test": "2-way (or higher) within-subjects ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels AnovaRM",
   "assumptions": [
    "Two+ within-subjects factors",
    "Sphericity"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → all within subjects",
   "code": "statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['a','b']).fit()",
   "notes": "",
   "leaf": true
  },
  "mixed_anova": {
   "id": "mixed_anova",
   "test": "Mixed ANOVA (between + within factors)",
   "family": "k-sample",
   "scipy": "statsmodels / pingouin.mixed_anova",
   "assumptions": [
    "At least one between- and one within-subjects factor",
    "Normality",
    "Sphericity for within factors"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → mixed design",
   "code": "pingouin.mixed_anova(data, dv='y', within='time', between='group', subject='id')",
   "notes": "",
   "leaf": true
  },
  "pearson": {
   "id": "pearson",
   "test": "Pearson correlation",
   "family": "association",
   "scipy": "scipy.stats.pearsonr",
   "assumptions": [
    "Both variables continuous and bivariate normal",
    "Linear relationship"
   ],
   "effect_size": "r (with 95% CI)",
   "reference": "Grosofsky tree: both interval/ratio, normal",
   "code": "scipy.stats.pearsonr(x, y)",
   "notes": "",
   "leaf": true
  },
  "rank_corr": {
   "id": "rank_corr",
   "test": "Rank correlation (Spearman)",
   "family": "association",
   "scipy": "scipy.stats.spearmanr",
   "assumptions": [
    "Ordinal or non-normal variables",
    "Monotonic relationship"
   ],
   "effect_size": "ρ (rho)",
   "reference": "Grosofsky tree: ordinal / non-normal variables",
   "code": "scipy.stats.spearmanr(x, y)",
   "notes": "",
   "leaf": true
  },
  "gof_leaf": {
   "id": "gof",
   "test": "χ² goodness-of-fit test",
   "family": "categorical",
   "scipy": "scipy.stats.chisquare",
   "assumptions": [
    "One categorical variable",
    "Expected counts from theory",
    "Expected ≥ 5 per cell"
   ],
   "effect_size": "Cramér's V / ω",
   "reference": "Grosofsky tree: nominal → 1 variable → observed vs expected",
   "code": "scipy.stats.chisquare(observed, f_exp=expected)",
   "notes": "",
   "leaf": true
  },
  "ztest_leaf": {
   "id": "ztest",
   "test": "z-test (single sample)",
   "family": "one-sample",
   "scipy": "scipy.stats.norm",
   "assumptions": [
    "Interval/ratio data",
    "Variance known",
    "Normal distribution"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 1 variable → variance known",
   "code": "z = (xbar - mu0)/(sigma/sqrt(n))",
   "notes": "",
   "leaf": true
  },
  "ttest1_leaf": {
   "id": "ttest1",
   "test": "Student's t-test (single sample)",
   "family": "one-sample",
   "scipy": "scipy.stats.ttest_1samp",
   "assumptions": [
    "Interval/ratio data",
    "Variance unknown"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 1 variable → variance unknown",
   "code": "scipy.stats.ttest_1samp(x, popmean=mu0)",
   "notes": "",
   "leaf": true
  },
  "chisq_ind_leaf": {
   "id": "chisq_ind",
   "test": "χ² test of independence",
   "family": "categorical",
   "scipy": "scipy.stats.chi2_contingency",
   "assumptions": [
    "Two nominal variables",
    "Independent observations",
    "Expected ≥ 5 per cell"
   ],
   "effect_size": "Cramér's V",
   "reference": "Grosofsky tree: nominal → relationship between 2 variables",
   "code": "scipy.stats.chi2_contingency(table)",
   "notes": "",
   "leaf": true
  },
  "ind_t_leaf": {
   "id": "ind_t",
   "test": "Independent-samples t-test",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_ind",
   "assumptions": [
    "Interval/ratio DV",
    "2 levels (between subjects)",
    "Normality",
    "Homogeneity of variance (or Welch)"
   ],
   "effect_size": "Cohen's d",
   "reference": "Grosofsky tree: interval/ratio → 2 levels → between subjects",
   "code": "scipy.stats.ttest_ind(g1, g2)",
   "notes": "",
   "leaf": true
  },
  "dep_t_leaf": {
   "id": "dep_t",
   "test": "Dependent-samples t-test (paired)",
   "family": "two-sample",
   "scipy": "scipy.stats.ttest_rel",
   "assumptions": [
    "Interval/ratio DV",
    "2 levels (within subjects)",
    "Normality of differences"
   ],
   "effect_size": "Cohen's d (paired)",
   "reference": "Grosofsky tree: interval/ratio → 2 levels → within subjects",
   "code": "scipy.stats.ttest_rel(before, after)",
   "notes": "",
   "leaf": true
  },
  "mw_leaf": {
   "id": "mw",
   "test": "Mann-Whitney U test",
   "family": "two-sample",
   "scipy": "scipy.stats.mannwhitneyu",
   "assumptions": [
    "Ordinal/continuous DV",
    "2 independent groups",
    "Non-normal"
   ],
   "effect_size": "Rank-biserial r",
   "reference": "Grosofsky tree: ordinal → 2 groups → between subjects",
   "code": "scipy.stats.mannwhitneyu(g1, g2)",
   "notes": "",
   "leaf": true
  },
  "wilcoxon_leaf": {
   "id": "wilcoxon",
   "test": "Wilcoxon signed-rank test",
   "family": "two-sample",
   "scipy": "scipy.stats.wilcoxon",
   "assumptions": [
    "Ordinal/continuous DV",
    "2 dependent groups",
    "Non-normal differences"
   ],
   "effect_size": "Rank-biserial r",
   "reference": "Grosofsky tree: ordinal → 2 groups → within subjects",
   "code": "scipy.stats.wilcoxon(before, after)",
   "notes": "",
   "leaf": true
  },
  "sign_leaf": {
   "id": "sign",
   "test": "Sign test (quick but not very accurate)",
   "family": "two-sample",
   "scipy": "scipy.stats.binomtest",
   "assumptions": [
    "Ordinal/paired data",
    "Non-normal",
    "Quick check"
   ],
   "effect_size": "—",
   "reference": "Grosofsky tree: ordinal → within subjects → quick alternative",
   "code": "scipy.stats.binomtest(k_pos, n_pairs, p=0.5)",
   "notes": "",
   "leaf": true
  },
  "bw_anova_leaf": {
   "id": "bw_anova",
   "test": "One-way between-subjects ANOVA",
   "family": "k-sample",
   "scipy": "scipy.stats.f_oneway",
   "assumptions": [
    "Interval/ratio DV",
    "3+ groups between subjects",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "η²",
   "reference": "Grosofsky tree: interval/ratio → 3+ levels → between subjects",
   "code": "scipy.stats.f_oneway(*groups)",
   "notes": "",
   "leaf": true
  },
  "ws_anova_leaf": {
   "id": "ws_anova",
   "test": "One-way within-subjects ANOVA (repeated measures)",
   "family": "k-sample",
   "scipy": "statsmodels AnovaRM",
   "assumptions": [
    "Interval/ratio DV",
    "3+ levels within subjects",
    "Sphericity"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: interval/ratio → 3+ levels → within subjects",
   "code": "statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['time']).fit()",
   "notes": "",
   "leaf": true
  },
  "kw_leaf": {
   "id": "kw",
   "test": "Kruskal-Wallis test",
   "family": "k-sample",
   "scipy": "scipy.stats.kruskal",
   "assumptions": [
    "Ordinal/continuous DV",
    "3+ independent groups",
    "Non-normal"
   ],
   "effect_size": "ε²",
   "reference": "Grosofsky tree: ordinal → 3+ groups → between subjects",
   "code": "scipy.stats.kruskal(*groups)",
   "notes": "",
   "leaf": true
  },
  "friedman_leaf": {
   "id": "friedman",
   "test": "Friedman test",
   "family": "k-sample",
   "scipy": "scipy.stats.friedmanchisquare",
   "assumptions": [
    "Ordinal/continuous DV",
    "3+ related groups",
    "Non-normal"
   ],
   "effect_size": "Kendall's W",
   "reference": "Grosofsky tree: ordinal → 3+ groups → within subjects",
   "code": "scipy.stats.friedmanchisquare(*related_groups)",
   "notes": "",
   "leaf": true
  },
  "two_bw_anova_leaf": {
   "id": "two_bw_anova",
   "test": "2-way (or higher) between-subjects ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels ols + anova_lm",
   "assumptions": [
    "Two+ between-subjects factors",
    "Normality",
    "Homogeneity of variance"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → all between subjects",
   "code": "smf.ols('y ~ C(a) * C(b)', data).fit()",
   "notes": "",
   "leaf": true
  },
  "two_ws_anova_leaf": {
   "id": "two_ws_anova",
   "test": "2-way (or higher) within-subjects ANOVA",
   "family": "k-sample",
   "scipy": "statsmodels AnovaRM",
   "assumptions": [
    "Two+ within-subjects factors",
    "Sphericity"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → all within subjects",
   "code": "statsmodels.stats.anova.AnovaRM(df, 'y', 'subject', within=['a','b']).fit()",
   "notes": "",
   "leaf": true
  },
  "mixed_anova_leaf": {
   "id": "mixed_anova",
   "test": "Mixed ANOVA (between + within factors)",
   "family": "k-sample",
   "scipy": "statsmodels / pingouin.mixed_anova",
   "assumptions": [
    "At least one between- and one within-subjects factor",
    "Normality",
    "Sphericity for within factors"
   ],
   "effect_size": "Partial η²",
   "reference": "Grosofsky tree: ≥2 IVs → mixed design",
   "code": "pingouin.mixed_anova(data, dv='y', within='time', between='group', subject='id')",
   "notes": "",
   "leaf": true
  },
  "pearson_leaf": {
   "id": "pearson",
   "test": "Pearson correlation",
   "family": "association",
   "scipy": "scipy.stats.pearsonr",
   "assumptions": [
    "Both variables continuous and bivariate normal",
    "Linear relationship"
   ],
   "effect_size": "r (with 95% CI)",
   "reference": "Grosofsky tree: both interval/ratio, normal",
   "code": "scipy.stats.pearsonr(x, y)",
   "notes": "",
   "leaf": true
  },
  "rank_corr_leaf": {
   "id": "rank_corr",
   "test": "Rank correlation (Spearman)",
   "family": "association",
   "scipy": "scipy.stats.spearmanr",
   "assumptions": [
    "Ordinal or non-normal variables",
    "Monotonic relationship"
   ],
   "effect_size": "ρ (rho)",
   "reference": "Grosofsky tree: ordinal / non-normal variables",
   "code": "scipy.stats.spearmanr(x, y)",
   "notes": "",
   "leaf": true
  }
 }
};
