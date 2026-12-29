"""Discover the causal graph from the production data with the PC algorithm."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa
from causallearn.graph.Endpoint import Endpoint
from causallearn.search.ConstraintBased.PC import pc

from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import DISCOVERED_EDGES

INPUTS = ("production_data",)
OUTPUTS = ("discovered_edges",)


def _endpoint_name(endpoint: object) -> str:
    """Map a causal-learn endpoint mark to a short name."""
    if endpoint == Endpoint.TAIL:
        return "tail"
    if endpoint == Endpoint.ARROW:
        return "arrow"
    if endpoint == Endpoint.CIRCLE:
        return "circle"
    return "unknown"


@dataclass(frozen=True)
class Params:
    """Parameters for causal discovery."""

    alpha: float = 0.05


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the edges the PC algorithm discovers, with their endpoint marks."""
    if not 0.0 < params.alpha < 1.0:
        message = f"Parameter alpha is {params.alpha}; it must be between 0 and 1"
        raise ValueError(message)
    data = inputs["production_data"].drop(["id"]).to_pandas()
    discovered = pc(
        data.to_numpy(),
        alpha=params.alpha,
        node_names=list(data.columns),
        show_progress=False,
    )
    rows = []
    for edge in discovered.G.get_graph_edges():
        rows.append(
            {
                "source": edge.get_node1().get_name(),
                "target": edge.get_node2().get_name(),
                "source_endpoint": _endpoint_name(edge.get_endpoint1()),
                "target_endpoint": _endpoint_name(edge.get_endpoint2()),
            }
        )
    rows.sort(key=lambda row: (row["source"], row["target"]))
    return {
        "discovered_edges": align(
            pa.Table.from_pylist(rows, schema=DISCOVERED_EDGES), DISCOVERED_EDGES
        )
    }
