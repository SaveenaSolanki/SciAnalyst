"""SciAnalyst Viz Guide — Intelligent Chart Chooser & Analysis Decision Tree.

Given your data structure and scientific question, this module recommends
the optimal visualization and statistical test. Like Highcharts Chart Chooser
but designed for scientific data.

Usage:
    from scianalyst.viz_guide import recommend_plot, explain_data
    
    # Auto-recommend based on data
    guide = recommend_plot(data=df, question="Compare groups")
    print(guide.plot_type)
    print(guide.statistical_test)
    
    # Or use the interactive decision tree
    guide = VizGuide()
    guide.ask("How many groups?") -> guide.recommend()
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
import pandas as pd
import numpy as np


@dataclass
class PlotRecommendation:
    """Complete recommendation for a scientific plot + statistics."""
    plot_type: str
    plot_name: str
    description: str
    statistical_test: str
    effect_size: str
    assumptions: list[str]
    alternatives: list[str]
    python_code: str = ""
    matplotlib_function: str = ""
    citation: str = ""


@dataclass
class AxisGuide:
    """What to put on X, Y, colour, size, facet."""
    x: str = ""
    y: str = ""
    hue: str = ""
    size: str = ""
    facet: str = ""
    style: str = ""


class VizGuide:
    """Interactive chart chooser for scientific data."""

    def __init__(self):
        self.data = None
        self.n_groups = 0
        self.n_variables = 0
        self.variable_types: dict[str, str] = {}  # col -> categorical/numerical/time
        self.has_paired = False
        self.has_time = False
        self.has_hierarchy = False
        self.sample_size = 0
        
    def analyze(self, data: pd.DataFrame) -> "VizGuide":
        """Auto-analyze dataset structure."""
        self.data = data
        self.sample_size = len(data)
        self.n_variables = len(data.columns)
        
        for col in data.columns:
            dtype = str(data[col].dtype)
            n_unique = data[col].nunique()
            if "float" in dtype or "int" in dtype:
                if n_unique > 12:
                    self.variable_types[col] = "numerical"
                else:
                    self.variable_types[col] = "categorical"
            elif "datetime" in dtype:
                self.variable_types[col] = "time"
            else:
                self.variable_types[col] = "categorical" if n_unique <= 50 else "id"
        
        n_cat = sum(1 for v in self.variable_types.values() if v == "categorical")
        n_num = sum(1 for v in self.variable_types.values() if v == "numerical")
        self.n_groups = n_cat
        
        # Detect paired structure
        if "subject" in data.columns or "subject_id" in data.columns or "patient" in data.columns:
            self.has_paired = True
        if "time" in data.columns or "timepoint" in data.columns:
            self.has_time = True
        
        return self
    
    def questions(self) -> list[str]:
        """Return list of answerable questions based on data."""
        qs = []
        num_cols = [c for c, t in self.variable_types.items() if t == "numerical"]
        cat_cols = [c for c, t in self.variable_types.items() if t == "categorical"]
        
        if len(num_cols) >= 1 and len(cat_cols) >= 1:
            qs.append(f"Does {num_cols[0]} differ across {cat_cols[0]} groups?")
        if len(num_cols) >= 2:
            qs.append(f"Are {num_cols[0]} and {num_cols[1]} correlated?")
        if len(num_cols) >= 1:
            qs.append(f"What is the distribution of {num_cols[0]}?")
        if len(cat_cols) >= 2:
            qs.append(f"How are {cat_cols[0]} and {cat_cols[1]} related?")
        if self.has_paired and len(num_cols) >= 1:
            qs.append(f"Does {num_cols[0]} change between paired measurements?")
        if self.has_time and len(num_cols) >= 1:
            qs.append(f"How does {num_cols[0]} change over time?")
        return qs
    
    def recommend(self, question: str = "", outcome: str = "", group: str = "") -> PlotRecommendation:
        """Recommend the optimal plot and statistical test."""
        num_cols = [c for c, t in self.variable_types.items() if t == "numerical"]
        cat_cols = [c for c, t in self.variable_types.items() if t == "categorical"]
        
        outcome = outcome or (num_cols[0] if num_cols else "")
        group = group or (cat_cols[0] if cat_cols else "")
        
        # Decision tree
        if self.has_paired and outcome and group:
            return self._paired_recommendation(outcome, group)
        elif self.has_time and outcome:
            return self._time_series_recommendation(outcome)
        elif len(cat_cols) >= 2 and len(num_cols) >= 1:
            return self._multi_group_recommendation(outcome, group, cat_cols)
        elif len(num_cols) >= 2:
            return self._correlation_recommendation(num_cols[0], num_cols[1])
        elif outcome:
            return self._distribution_recommendation(outcome)
        else:
            return self._default_recommendation()
    
    def _paired_recommendation(self, outcome: str, group: str) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="paired_raincloud",
            plot_name="Raincloud + Paired Lines",
            description=f"Shows distribution of {outcome} across {group} with paired individual trajectories. Best for before/after designs.",
            statistical_test="Wilcoxon signed-rank test (paired)",
            effect_size="Median paired difference with 95% CI",
            assumptions=["Paired observations", "No extreme outliers in differences"],
            alternatives=["Paired dot plot", "Slopegraph", "Dumbbell plot"],
            python_code=f"scianalyst.raincloud(data, x='{group}', y='{outcome}', paired=True)",
            matplotlib_function="raincloud",
        )
    
    def _multi_group_recommendation(self, outcome: str, group: str, cat_cols: list) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="box_violin_beeswarm",
            plot_name="Box + Violin + Beeswarm",
            description=f"Full distribution comparison of {outcome} across {group} groups. Shows median, IQR, density and all individual points.",
            statistical_test="Kruskal-Wallis (3+ groups) or Mann-Whitney U (2 groups)",
            effect_size="Epsilon-squared for KW, rank-biserial for MW",
            assumptions=["Independent groups", "n >= 3 per group"],
            alternatives=["Raincloud plot", "Ridgeline plot", "ECDF plot"],
            python_code=f"scianalyst.box_violin_beeswarm(data, x='{group}', y='{outcome}')",
            matplotlib_function="box_violin_beeswarm",
        )
    
    def _correlation_recommendation(self, x: str, y: str) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="scatter_regression",
            plot_name="Scatter + Regression",
            description=f"Relationship between {x} and {y} with linear regression line and confidence band.",
            statistical_test="Spearman correlation (default) or Pearson (if normal)",
            effect_size="Spearman's rho with 95% CI",
            assumptions=["Monotonic relationship (Spearman) or linear (Pearson)", "No extreme outliers"],
            alternatives=["Correlation heatmap", "Split-triangle heatmap", "Pair matrix"],
            python_code=f"scianalyst.scatter_regression(data, x='{x}', y='{y}')",
            matplotlib_function="scatter_regression",
        )
    
    def _distribution_recommendation(self, col: str) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="raincloud",
            plot_name="Raincloud Plot",
            description=f"Full distribution of {col}: violin (density), box (quartiles), and all individual points.",
            statistical_test="Shapiro-Wilk normality test",
            effect_size="Skewness and kurtosis",
            assumptions=["Continuous variable", "n >= 5"],
            alternatives=["Histogram", "Density plot", "ECDF", "Boxen plot"],
            python_code=f"scianalyst.raincloud(data, x='{col}')",
            matplotlib_function="raincloud",
        )
    
    def _time_series_recommendation(self, outcome: str) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="slopegraph",
            plot_name="Slopegraph",
            description=f"Individual trajectories of {outcome} over time.",
            statistical_test="Mixed-effects model or repeated-measures ANOVA",
            effect_size="Cohen's f or partial eta-squared",
            assumptions=["Subjects measured at each timepoint", "Spatiotemporal correlation structure"],
            alternatives=["Bump chart", "Paired dot plot", "Line plot with error ribbon"],
            python_code=f"scianalyst.slopegraph(data, x='time', y='{outcome}', subject='subject')",
            matplotlib_function="slopegraph",
        )
    
    def _default_recommendation(self) -> PlotRecommendation:
        return PlotRecommendation(
            plot_type="pair_matrix",
            plot_name="Pair Matrix",
            description="Complete pairwise overview: correlation (upper), density (diagonal), scatter (lower).",
            statistical_test="Pearson correlation for each pair with FDR correction",
            effect_size="Pearson r with 95% CI",
            assumptions=["Continuous variables", "n > 10", "No perfect collinearity"],
            alternatives=["Correlation heatmap", "Split-triangle heatmap"],
            python_code="scianalyst.pair_matrix(data)",
            matplotlib_function="pair_matrix",
        )


# Quick functional API
def recommend_plot(data: pd.DataFrame | None = None,
                   question: str = "",
                   outcome: str = "",
                   group: str = "") -> PlotRecommendation:
    """One-call recommendation. If no data provided, returns general guidance."""
    if data is not None:
        guide = VizGuide().analyze(data)
        return guide.recommend(question, outcome, group)
    return _general_guidance(question)


def explain_data(data: pd.DataFrame) -> dict:
    """Return a complete data profile with recommendations."""
    guide = VizGuide().analyze(data)
    questions = guide.questions()
    recs = []
    for q in questions[:3]:
        rec = guide.recommend(q)
        recs.append({
            "question": q,
            "plot": rec.plot_type,
            "test": rec.statistical_test,
            "code": rec.python_code,
        })
    return {
        "shape": list(data.shape),
        "columns": list(data.columns),
        "variable_types": guide.variable_types,
        "has_paired": guide.has_paired,
        "has_time": guide.has_time,
        "sample_size": guide.sample_size,
        "answerable_questions": questions,
        "recommended_analyses": recs,
    }


def _general_guidance(question: str) -> PlotRecommendation:
    """Return general guidance when no data is provided, keyed to common question patterns."""
    question_lower = question.lower()
    if "group" in question_lower or "compare" in question_lower or "differ" in question_lower:
        return PlotRecommendation(
            plot_type="box_violin_beeswarm",
            plot_name="Box + Violin + Beeswarm",
            description="Compare distributions across groups with full density, quartiles, and individual points.",
            statistical_test="Kruskal-Wallis (3+) or Mann-Whitney U (2 groups)",
            effect_size="Epsilon-squared (KW) or rank-biserial r (MW)",
            assumptions="Independent observations per group",
            alternatives=["Raincloud plot", "Ridgeline plot", "Paired dot plot"],
        )
    elif "correlat" in question_lower or "relat" in question_lower or "associat" in question_lower:
        return PlotRecommendation(
            plot_type="scatter_regression",
            plot_name="Scatter + Regression",
            description="Visualise relationship with linear regression and confidence band.",
            statistical_test="Spearman or Pearson correlation",
            effect_size="Spearman's rho with 95% bootstrap CI",
            assumptions="Monotonic or linear relationship, no extreme outliers",
            alternatives=["Correlation heatmap", "Pair matrix", "Split-triangle heatmap"],
        )
    elif "distribut" in question_lower or "histogram" in question_lower:
        return PlotRecommendation(
            plot_type="raincloud",
            plot_name="Raincloud Plot",
            description="Full distribution with violin density, boxplot quartiles, and individual points.",
            statistical_test="Shapiro-Wilk normality test",
            effect_size="Skewness and kurtosis",
            assumptions="Continuous variable, n >= 5",
            alternatives=["ECDF", "Ridgeline", "Boxen plot", "Half-violin"],
        )
    elif "time" in question_lower or "trend" in question_lower or "traject" in question_lower:
        return PlotRecommendation(
            plot_type="slopegraph",
            plot_name="Slopegraph",
            description="Individual trajectories over time, showing each subject's path.",
            statistical_test="Mixed-effects model or RM-ANOVA",
            effect_size="Cohen's f or partial eta-squared",
            assumptions="Subjects measured repeatedly, spatiotemporal correlation",
            alternatives=["Bump chart", "Line plot + error ribbon", "Paired dot plot"],
        )
    elif "surviv" in question_lower or "kaplan" in question_lower:
        return PlotRecommendation(
            plot_type="kaplan_meier",
            plot_name="Kaplan-Meier Survival",
            description="Survival curves with censoring marks and at-risk table.",
            statistical_test="Log-rank test",
            effect_size="Hazard ratio with 95% CI",
            assumptions="Proportional hazards, non-informative censoring",
            alternatives="Cumulative incidence plot",
        )
    elif "benchmark" in question_lower or "model" in question_lower or "method" in question_lower:
        return PlotRecommendation(
            plot_type="critical_difference",
            plot_name="Critical Difference Diagram",
            description="Statistical significance of ranking differences across models/datasets.",
            statistical_test="Friedman + Nemenyi post-hoc",
            effect_size="Kendall's W (coefficient of concordance)",
            assumptions="Matched observations across models, n_datasets >= 3",
            alternatives=["Bump chart", "Win-tie-loss matrix", "Rank heatmap"],
        )
    else:
        return PlotRecommendation(
            plot_type="pair_matrix",
            plot_name="Pair Matrix",
            description="Complete overview: correlations (upper), densities (diagonal), scatter (lower).",
            statistical_test="Pearson correlation per pair with FDR correction",
            effect_size="Pearson r with 95% CI",
            assumptions="Continuous variables, n > 10",
            alternatives=["Correlation heatmap", "Split-triangle heatmap"],
        )

from .doctor import (
    diagnose, find_problem, find_data_pattern, plot_decision_tree,
    COMMON_ERRORS, BIO_PROBLEMS, DATA_PATTERNS,
    PlotError, BioProblem, DataToPlot,
)
