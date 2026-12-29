"""Fit a structural causal model and report the mechanism fitted to each node."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from manufacturing_root_cause_analysis import graph
from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import MODEL_MECHANISMS

INPUTS = ("production_data", "graph_edges")
OUTPUTS = ("model_mechanisms",)


@dataclass(frozen=True)
class Params:
    """Parameters for the causal model fit."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return, per graph node, the fitted mechanism, prediction model and parents."""
    data = inputs["production_data"].drop(["id"]).to_pandas()
    causal_graph = graph.build_graph(inputs["graph_edges"])
    scm = graph.fit_scm(causal_graph, data)
    rows = []
    for node in sorted(causal_graph.nodes):
        mechanism = scm.causal_mechanism(node)
        prediction = getattr(mechanism, "prediction_model", None)
        sklearn_model = getattr(prediction, "sklearn_model", None)
        rows.append(
            {
                "node": node,
                "mechanism": type(mechanism).__name__,
                "prediction_model": type(sklearn_model).__name__
                if sklearn_model is not None
                else "",
                "parents": sorted(causal_graph.predecessors(node)),
            }
        )
    return {
        "model_mechanisms": align(
            pa.Table.from_pylist(rows, schema=MODEL_MECHANISMS), MODEL_MECHANISMS
        )
    }
