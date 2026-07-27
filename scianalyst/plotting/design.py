"""Experimental design inference — detect pairing, nesting, pseudo-replication."""
from __future__ import annotations
import pandas as pd
import numpy as np
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class DesignInference:
    """What we infer about the experimental design from the data."""
    experimental_unit: str | None = None
    pairing_key: str | None = None
    repeated_measures: bool = False
    has_batch: bool = False
    has_fold: bool = False
    has_seed: bool = False
    has_subject: bool = False
    n_biological_replicates: int | None = None
    n_technical_replicates: int | None = None
    pseudoreplication_warning: str | None = None
    recommended_aggregation: str | None = None
    variable_types: dict[str, str] = field(default_factory=dict)
    n_groups: dict[str, int] = field(default_factory=dict)


def infer_design(df: pd.DataFrame) -> DesignInference:
    """Analyse DataFrame columns to infer experimental design."""
    d = DesignInference()
    col_lower = {c: c.lower() for c in df.columns}

    # Detect known columns
    id_keywords = ["subject", "patient", "subject_id", "participant", "donor", "mouse", "animal"]
    for col, low in col_lower.items():
        if low in id_keywords:
            d.experimental_unit = col
            d.has_subject = True
            d.pairing_key = col
        if low in ("fold", "cv", "split", "replicate"):
            d.has_fold = True
        if low in ("seed", "random_seed", "trial", "run_num"):
            d.has_seed = True
        if low in ("batch", "plate", "batch_id", "run_id"):
            d.has_batch = True
        if low in ("time", "timepoint", "day", "week", "month", "visit", "session"):
            d.repeated_measures = True

    # Classify variable types
    for col in df.columns:
        if df[col].dtype in ("float64", "int64", "float32", "int32"):
            uniq = df[col].nunique()
            if uniq < 6:
                d.variable_types[col] = "categorical"
            elif uniq / max(len(df), 1) > 0.8:
                d.variable_types[col] = "continuous_id"
            else:
                d.variable_types[col] = "continuous"
        else:
            d.variable_types[col] = "categorical"

    # Count groups per categorical
    for col, vt in d.variable_types.items():
        if vt == "categorical":
            d.n_groups[col] = df[col].nunique()

    # Pseudoreplication warnings
    if d.has_fold and d.has_seed:
        d.pseudoreplication_warning = (
            "Both 'fold' and 'seed' columns detected. "
            "Do NOT treat them as independent biological replicates. "
            "Aggregate within dataset first, then pair across conditions."
        )
        d.recommended_aggregation = "dataset_or_experimental_unit"
    elif d.has_fold:
        d.pseudoreplication_warning = (
            "'fold' column detected. "
            "Folds are NOT independent biological replicates. "
            "Use dataset-level aggregation."
        )
    elif d.has_seed:
        d.pseudoreplication_warning = (
            "'seed' column detected. "
            "Seeds are NOT independent samples. "
            "Aggregate within each seed before comparing."
        )

    # Estimate biological vs technical replicates
    if d.experimental_unit and d.experimental_unit in df.columns:
        d.n_biological_replicates = df[d.experimental_unit].nunique()
        d.n_technical_replicates = len(df) // d.n_biological_replicates if d.n_biological_replicates else None

    return d
