"""Small, explicit analysis functions for simulated experiment records."""

from __future__ import annotations

import math
import random
from statistics import mean, stdev
from typing import Iterable, Mapping


def _arm_values(
    rows: Iterable[Mapping[str, object]],
    outcome: str,
) -> tuple[list[float], list[float]]:
    control: list[float] = []
    treatment: list[float] = []
    for row in rows:
        value = float(row[outcome])
        (treatment if bool(row["assigned"]) else control).append(value)
    if not control or not treatment:
        raise ValueError("both assignment arms must contain at least one row")
    return control, treatment


def difference_in_means(
    rows: Iterable[Mapping[str, object]],
    outcome: str = "outcome",
) -> dict[str, float | int]:
    """Return an unadjusted intention-to-treat contrast and a Wald interval."""
    control, treatment = _arm_values(rows, outcome)
    control_mean = mean(control)
    treatment_mean = mean(treatment)
    estimate = treatment_mean - control_mean

    def sample_variance(values: list[float]) -> float:
        if len(values) < 2:
            return 0.0
        center = mean(values)
        return sum((value - center) ** 2 for value in values) / (len(values) - 1)

    standard_error = math.sqrt(
        sample_variance(control) / len(control)
        + sample_variance(treatment) / len(treatment)
    )
    return {
        "control_mean": control_mean,
        "treatment_mean": treatment_mean,
        "estimate": estimate,
        "standard_error": standard_error,
        "ci_95_low": estimate - 1.96 * standard_error,
        "ci_95_high": estimate + 1.96 * standard_error,
        "control_n": len(control),
        "treatment_n": len(treatment),
    }


def sample_ratio_mismatch(
    assignments: Iterable[bool],
    expected_treatment_share: float = 0.5,
    tolerance: float = 0.05,
) -> dict[str, float | int | bool]:
    """Flag a large absolute allocation deviation; this is a screen, not a test."""
    values = list(assignments)
    if not values:
        raise ValueError("assignments cannot be empty")
    if not 0.0 < expected_treatment_share < 1.0:
        raise ValueError("expected_treatment_share must be strictly between 0 and 1")
    if not 0.0 <= tolerance < 1.0:
        raise ValueError("tolerance must be between 0 and 1")
    observed = sum(bool(value) for value in values) / len(values)
    deviation = observed - expected_treatment_share
    return {
        "users": len(values),
        "observed_treatment_share": observed,
        "expected_treatment_share": expected_treatment_share,
        "absolute_deviation": abs(deviation),
        "tolerance": tolerance,
        "flagged": abs(deviation) > tolerance,
    }


def interference_diagnostic(
    rows: Iterable[Mapping[str, object]],
    threshold: float = 0.25,
) -> dict[str, float | int | None]:
    """Describe outcome differences by neighbour exposure among controls.

    This is not a causal spillover estimate: peer exposure is not independently
    randomized within the control group.
    """
    if not 0.0 <= threshold <= 1.0:
        raise ValueError("threshold must be between 0 and 1")
    low: list[float] = []
    high: list[float] = []
    for row in rows:
        if bool(row["assigned"]):
            continue
        share = float(row["treated_neighbor_share"])
        (high if share >= threshold else low).append(float(row["outcome"]))

    low_mean = mean(low) if low else None
    high_mean = mean(high) if high else None
    difference = (
        high_mean - low_mean
        if low_mean is not None and high_mean is not None
        else None
    )
    return {
        "threshold": threshold,
        "unexposed_control_n": len(low),
        "exposed_control_n": len(high),
        "unexposed_control_rate": low_mean,
        "exposed_control_rate": high_mean,
        "observed_spillover_difference": difference,
    }


def summarize_replications(records: list[Mapping[str, object]]) -> dict[str, float | int]:
    """Summarise repeated estimates without treating users as independent runs."""
    if not records:
        raise ValueError("records cannot be empty")
    estimates = [float(row["observed_itt"]) for row in records]
    references = [float(row["direct_effect_reference"]) for row in records]
    gaps = [float(row["observed_minus_direct_reference"]) for row in records]
    control_exposure = [float(row["control_neighbor_exposure"]) for row in records]
    return {
        "replications": len(records),
        "mean_observed_itt": mean(estimates),
        "sd_observed_itt_between_replications": stdev(estimates) if len(estimates) > 1 else 0.0,
        "mean_direct_effect_reference": mean(references),
        "mean_observed_minus_direct_reference": mean(gaps),
        "mean_control_neighbor_exposure": mean(control_exposure),
    }
