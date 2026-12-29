"""Attribute a change in defect rate between two production batches to root causes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pyarrow as pa
from dowhy import gcm

from manufacturing_root_cause_analysis import graph
from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import QUALITY_DROP_ATTRIBUTION

INPUTS = ("production_data", "production_data_shifted", "graph_edges")
OUTPUTS = ("quality_drop_attribution",)


@dataclass(frozen=True)
class Params:
    """Parameters for the quality-drop attribution."""

    target_node: str = "quality"
    num_bootstrap_resamples: int = 10
    random_state: int = 42


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return each node's share of the change in defect rate, with a bootstrap interval."""
    if params.num_bootstrap_resamples < 1:
        message = (
            f"Parameter num_bootstrap_resamples is {params.num_bootstrap_resamples}; "
            "it must be at least 1"
        )
        raise ValueError(message)
    baseline = inputs["production_data"]
    shifted = inputs["production_data_shifted"]
    if params.target_node not in baseline.column_names:
        message = f"Parameter target_node {params.target_node!r} is not a column of production_data"
        raise ValueError(message)
    old_data = baseline.drop(["id"]).to_pandas()
    new_data = shifted.drop(["id"]).to_pandas()
    causal_graph = graph.build_graph(inputs["graph_edges"])
    scm = graph.fit_scm(causal_graph, old_data)

    def estimate() -> dict[str, float]:
        return gcm.distribution_change(
            scm,
            old_data,
            new_data,
            target_node=params.target_node,
            difference_estimation_func=lambda old, new: float(np.mean(new) - np.mean(old)),
        )

    gcm.config.disable_progress_bars()
    np.random.seed(params.random_state)
    medians, intervals = gcm.confidence_intervals(
        estimate, num_bootstrap_resamples=params.num_bootstrap_resamples
    )
    rows = []
    for node in sorted(causal_graph.nodes):
        interval = np.asarray(intervals[node]).ravel()
        rows.append(
            {
                "node": node,
                "target_node": params.target_node,
                "estimate": float(medians[node]),
                "ci_low": float(interval[0]),
                "ci_high": float(interval[1]),
            }
        )
    return {
        "quality_drop_attribution": align(
            pa.Table.from_pylist(rows, schema=QUALITY_DROP_ATTRIBUTION), QUALITY_DROP_ATTRIBUTION
        )
    }
