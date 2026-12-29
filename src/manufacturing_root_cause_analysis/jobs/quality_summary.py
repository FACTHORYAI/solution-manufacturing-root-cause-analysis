"""Defect rates per quality check and the correlation of each feature with quality."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from manufacturing_root_cause_analysis import io
from manufacturing_root_cause_analysis.jobs._duck import align, run_query
from manufacturing_root_cause_analysis.schemas import FEATURE_CORRELATIONS, QUALITY_SUMMARY

INPUTS = ("production_data",)
OUTPUTS = ("quality_summary", "feature_correlations")


@dataclass(frozen=True)
class Params:
    """Parameters for the quality summary."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the defect rate per check and the correlation of each feature with quality."""
    summary = run_query(io.read_sql("quality_summary"), inputs)
    correlations = run_query(io.read_sql("feature_correlations"), inputs)
    return {
        "quality_summary": align(summary, QUALITY_SUMMARY),
        "feature_correlations": align(correlations, FEATURE_CORRELATIONS),
    }
