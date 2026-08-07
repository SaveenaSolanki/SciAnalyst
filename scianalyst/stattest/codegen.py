"""Module 10 — Code Generator (Python + R).

Produces runnable analysis code per recommended analysis family.
The engine's per-test snippets are expanded here into complete blocks
with effect sizes, CIs, post-hoc and corrections where relevant.
"""
from __future__ import annotations

from typing import Any

from .engine import AnalysisRecommendation


def generate_python(rec: AnalysisRecommendation, design: Any) -> str:
    fam = rec.analysis_family
    if rec.primary_test == "ask_for_information":
        return "# Provide the missing design information to generate code."
    blocks = {
        "two_group_continuous": (
            "import numpy as np, scipy.stats as st\n"
            "g1, g2 = df[df['group'] == g1_label]['y'], df[df['group'] == g2_label]['y']\n"
            "res = st.ttest_ind(g1, g2, equal_var=False)          # Welch\n"
            "print('t =', res.statistic, 'p =', res.pvalue)\n"
            "d = (g1.mean() - g2.mean()) / np.sqrt(((len(g1)-1)*g1.var(ddof=1) + (len(g2)-1)*g2.var(ddof=1)) / (len(g1)+len(g2)-2))\n"
            "g = d * (1 - 3/(4*(len(g1)+len(g2)-2)-1))            # Hedges' g\n"
            "print('Hedges g =', g)"),
        "two_group_paired_continuous": (
            "import scipy.stats as st\n"
            "res = st.ttest_rel(before, after)                     # paired t\n"
            "diff = np.asarray(after) - np.asarray(before)\n"
            "dz = diff.mean() / diff.std(ddof=1)                   # Cohen's dz\n"
            "ci = st.t.interval(0.95, len(diff)-1, loc=diff.mean(), scale=diff.std(ddof=1)/np.sqrt(len(diff)))"),
        "two_group_paired_binary": (
            "# McNemar: discordant pairs b, c\n"
            "import scipy.stats as st\n"
            "chi2 = (b - c)**2 / (b + c)\n"
            "p = st.chi2.sf(chi2, 1)"),
        "two_group_binary": (
            "from scipy.stats import chi2_contingency, fisher_exact\n"
            "chi2, p, dof, exp = chi2_contingency(table)\n"
            "or_, p_fisher = fisher_exact(table)                   # if sparse"),
        "multigroup_continuous": (
            "import pingouin as pg\n"
            "pg.welch_anova(data, dv='y', between='group')\n"
            "pg.pairwise_gameshowell(data, dv='y', between='group')"),
        "multigroup_repeated": (
            "import scipy.stats as st\n"
            "st.friedmanchisquare(*[df[df['time']==t]['y'] for t in df['time'].unique()])"),
        "multigroup_categorical": (
            "from scipy.stats import chi2_contingency\n"
            "chi2, p, dof, exp = chi2_contingency(table)"),
        "association": (
            "import scipy.stats as st\n"
            "r, p = st.pearsonr(x, y)          # or spearmanr / kendalltau\n"
            "import pingouin as pg; pg.corr(x, y, method='pearson')   # r with CI"),
        "regression": (
            "import statsmodels.api as sm\n"
            "X = sm.add_constant(df[predictors])\n"
            "model = sm.OLS(df['y'], X).fit()\n"
            "print(model.summary())            # coefficients, CIs, R2\n"
            "model.conf_int(alpha=0.05)"),
        "categorical_association": (
            "from scipy.stats import chi2_contingency\n"
            "chi2, p, dof, exp = chi2_contingency(table)\n"
            "import numpy as np\n"
            "v = np.sqrt(chi2 / (table.sum() * (min(table.shape)-1)))  # Cramér's V"),
        "survival": (
            "from lifelines import KaplanMeierFitter, CoxPHFitter\n"
            "from lifelines.statistics import logrank_test\n"
            "kmf = KaplanMeierFitter().fit(t, event_observed=e)\n"
            "cph = CoxPHFitter().fit(df, duration_col='t', event_col='e')\n"
            "cph.print_summary()               # HRs + 95% CIs\n"
            "cph.check_assumptions(df)         # Schoenfeld PH check"),
        "rate_incidence": (
            "import statsmodels.api as sm, numpy as np\n"
            "model = sm.GLM(events, X, family=sm.families.Poisson(), "
            "offset=np.log(exposure)).fit()\n"
            "print(model.summary()); print(np.exp(model.params))   # rate ratios"),
        "agreement": (
            "import pingouin as pg\n"
            "pg.intraclass_corr(data, targets='id', raters='rater', ratings='y')\n"
            "# or Bland-Altman: mean bias ± 1.96 SD of differences"),
        "mixed_model": (
            "import statsmodels.formula.api as smf\n"
            "md = smf.mixedlm('y ~ x', data=df, groups=df['subject']).fit()\n"
            "print(md.summary()); print(md.conf_int())"),
        "one_sample": (
            "import scipy.stats as st\n"
            "st.ttest_1samp(x, popmean=mu0)\n"
            "st.t.interval(0.95, len(x)-1, loc=x.mean(), scale=st.sem(x))"),
        "multiple_testing": (
            "from statsmodels.stats.multitest import multipletests\n"
            "reject, q, _, _ = multipletests(pvals, method='fdr_bh')\n"
            "print('q-values:', q)"),
    }
    return blocks.get(fam, rec.code_python)


def generate_r(rec: AnalysisRecommendation, design: Any) -> str:
    fam = rec.analysis_family
    blocks = {
        "two_group_continuous": (
            "t.test(y ~ group, data = df, var.equal = FALSE)   # Welch\n"
            "library(effectsize)\n"
            "effectsize::cohens_d(y ~ group, data = df, pooled_sd = FALSE)"),
        "two_group_paired_continuous": "t.test(before, after, paired = TRUE)",
        "two_group_paired_binary": "mcnemar.test(table)",
        "two_group_binary": "chisq.test(table)   # or fisher.test(table)",
        "multigroup_continuous": (
            "oneway.test(y ~ group, data = df)                 # Welch ANOVA\n"
            "rstatix::games_howell_test(df, y ~ group)"),
        "multigroup_repeated": "friedman.test(y ~ time | id, data = df)",
        "association": "cor.test(x, y, method = 'pearson')   # or 'spearman'/'kendall'",
        "regression": "lm(y ~ x1 + x2, data = df)  # confint(model)",
        "categorical_association": "chisq.test(table)   # effectsize::cramers_v(table)",
        "survival": (
            "library(survival)\n"
            "fit <- survfit(Surv(t, e) ~ group, data = df)\n"
            "cox <- coxph(Surv(t, e) ~ predictors, data = df)\n"
            "summary(cox)   # HR + 95% CI"),
        "rate_incidence": "glm(events ~ group + offset(log(exposure)), family = poisson, data = df)",
        "agreement": "irr::icc(df, model = 'twoway', type = 'agreement')",
        "mixed_model": "library(lme4); lmer(y ~ x + (1 | subject), data = df)",
        "one_sample": "t.test(x, mu = mu0)",
        "multiple_testing": "p.adjust(pvals, method = 'BH')",
    }
    return blocks.get(fam, rec.code_r)
