"""StatisticalDesign — structured representation of a research problem.

Per the StatTest specification (§3): before any statistical procedure is
selected, the user's problem is converted into a structured design object.
Test selection never happens until the important elements are known.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Variable-type taxonomy (§5)
# ---------------------------------------------------------------------------

CONTINUOUS = "continuous"
COUNT = "count"
BINARY = "binary"
NOMINAL = "nominal"
ORDINAL = "ordinal"
PROPORTION = "proportion"
RATE = "rate"
TIME_TO_EVENT = "time_to_event"
IDENTIFIER = "identifier"
DATETIME = "datetime"

VARIABLE_TYPES = [
    CONTINUOUS, COUNT, BINARY, NOMINAL, ORDINAL, PROPORTION,
    RATE, TIME_TO_EVENT, IDENTIFIER, DATETIME,
]

#: variable types that are treated as numeric outcomes in model selection
NUMERIC_OUTCOME_TYPES = {CONTINUOUS, COUNT, PROPORTION, RATE}
DISCRETE_OUTCOME_TYPES = {COUNT, BINARY, ORDINAL, PROPORTION}


# ---------------------------------------------------------------------------
# Inferential goals (§4)
# ---------------------------------------------------------------------------

GOAL_ESTIMATE = "estimate_quantity"            # A
GOAL_ONE_SAMPLE = "compare_one_sample_reference"  # B
GOAL_TWO_GROUPS = "compare_two_groups"         # C
GOAL_MULTI_GROUPS = "compare_more_than_two_groups"  # D
GOAL_PAIRED = "compare_paired_matched"         # E
GOAL_REPEATED = "compare_repeated_measurements"  # F
GOAL_ASSOCIATION = "measure_association"       # G
GOAL_PREDICT_CONTINUOUS = "predict_continuous"  # H
GOAL_PREDICT_BINARY = "predict_binary"         # I
GOAL_PREDICT_ORDINAL = "predict_ordinal"       # J
GOAL_PREDICT_COUNT = "predict_count"           # K
GOAL_CATEGORICAL_ASSOC = "categorical_association"  # L
GOAL_PROPORTIONS = "analyze_proportions"       # M
GOAL_INCIDENCE = "analyze_incidence_rates"     # N
GOAL_SURVIVAL = "time_to_event_survival"       # O
GOAL_AGREEMENT = "agreement_reproducibility"   # P
GOAL_MULTIVARIATE = "several_predictors"       # Q
GOAL_HIERARCHICAL = "hierarchical_clustered"   # R
GOAL_LONGITUDINAL = "longitudinal"             # S
GOAL_MULTIPLE_TESTS = "multiple_hypothesis_tests"  # T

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
# Study designs
# ---------------------------------------------------------------------------

DESIGN_CROSS_SECTIONAL = "cross_sectional"
DESIGN_CASE_CONTROL = "case_control"
DESIGN_COHORT = "cohort"
DESIGN_RCT = "randomized_controlled_trial"
DESIGN_QUASI_EXPERIMENT = "quasi_experimental"
DESIGN_PREPOST = "pre_post"
DESIGN_OBSERVATIONAL = "observational"
DESIGN_META_ANALYSIS = "meta_analysis"

STUDY_DESIGNS = [
    DESIGN_CROSS_SECTIONAL, DESIGN_CASE_CONTROL, DESIGN_COHORT, DESIGN_RCT,
    DESIGN_QUASI_EXPERIMENT, DESIGN_PREPOST, DESIGN_OBSERVATIONAL,
    DESIGN_META_ANALYSIS,
]


@dataclass
class VariableSpec:
    """Metadata about one variable (never inferred purely from storage)."""
    name: str
    role: str                       # outcome | predictor | covariate | identifier | blocking | time | event | exposure
    type: Optional[str] = None      # one of VARIABLE_TYPES
    dtype: Optional[str] = None     # pandas/numpy dtype if known
    unique_values: Optional[int] = None
    levels: Optional[list] = None
    unit: Optional[str] = None
    coding: Optional[str] = None    # e.g. "0/1", "1-5 Likert", "categories"
    time_unit: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        return d


@dataclass
class StatisticalDesign:
    """Structured design object (§3). Test selection waits until this exists."""

    # --- question & inferential target ------------------------------------
    research_question: str = ""
    inferential_goal: Optional[str] = None      # one of GOALS
    hypothesis: str = ""
    null_hypothesis: str = ""
    alternative_hypothesis: str = ""

    # --- variables ---------------------------------------------------------
    outcome_variables: list[str] = field(default_factory=list)
    predictor_variables: list[str] = field(default_factory=list)
    covariates: list[str] = field(default_factory=list)

    outcome_type: Optional[str] = None
    predictor_type: Optional[str] = None        # continuous | categorical | mixed | none

    number_of_outcomes: int = 1
    number_of_predictors: int = 0
    number_of_groups: Optional[int] = None

    # --- design structure --------------------------------------------------
    study_design: Optional[str] = None
    sampling_unit: str = ""
    experimental_unit: str = ""
    independent_or_paired: Optional[str] = None   # independent | paired | repeated
    repeated_measures: bool = False
    longitudinal: bool = False
    nested_structure: bool = False
    clustered_structure: bool = False
    subject_identifier: Optional[str] = None
    blocking_variable: Optional[str] = None

    # --- sample ------------------------------------------------------------
    sample_size_total: Optional[int] = None
    sample_size_by_group: Optional[dict] = None
    n_biological: Optional[int] = None            # experimental units
    n_technical: Optional[int] = None             # measurements per unit
    unbalanced: bool = False

    # --- outcome characteristics -------------------------------------------
    distribution_family: Optional[str] = None     # normal | skewed | binomial | poisson | ...
    censored_data: bool = False
    time_to_event: bool = False
    count_data: bool = False
    rate_data: bool = False
    exposure_time: Optional[str] = None           # person-time variable for rates
    ordinal_data: bool = False
    expected_cell_counts: Optional[str] = None    # adequate | sparse | unknown

    # --- inference context -------------------------------------------------
    confounders: list[str] = field(default_factory=list)
    missing_data: str = "none"                    # none | mcar | mar | mnar | unknown
    missing_percentage: Optional[float] = None
    multiple_testing_context: str = "none"        # none | family | many
    number_of_hypotheses: Optional[int] = None
    desired_alpha: float = 0.05
    directional_hypothesis: str = "two_sided"     # two_sided | one_sided
    effect_size_required: bool = True
    confidence_level: float = 0.95

    # --- data-aware extras (Mode B) ----------------------------------------
    variables: dict[str, VariableSpec] = field(default_factory=dict)
    dataset_shape: Optional[tuple] = None
    technical_replicates: bool = False
    has_outliers: bool = False
    zero_variance_variables: list[str] = field(default_factory=list)

    # --- free-form notes ---------------------------------------------------
    notes: str = ""

    def __post_init__(self) -> None:
        if self.number_of_groups is None and self.number_of_predictors:
            self.number_of_groups = None  # left for engines to decide

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["variables"] = {k: v.to_dict() for k, v in self.variables.items()}
        return d

    # ------------------------------------------------------------------
    def missing_essentials(self) -> list[str]:
        """Smallest list of missing essential elements (§30)."""
        missing = []
        if not self.outcome_variables:
            missing.append("outcome variable")
        if self.outcome_type is None:
            missing.append("outcome variable type")
        if self.inferential_goal is None:
            missing.append("inferential goal")
        if self.number_of_predictors and not self.predictor_variables:
            missing.append("predictor variable")
        if self.number_of_groups is None and (
            self.inferential_goal in (GOAL_TWO_GROUPS, GOAL_MULTI_GROUPS)
        ):
            missing.append("number of groups")
        if self.independent_or_paired is None and (
            self.inferential_goal in (GOAL_TWO_GROUPS, GOAL_PAIRED, GOAL_REPEATED)
        ):
            missing.append("independent/paired/repeated structure")
        return missing
