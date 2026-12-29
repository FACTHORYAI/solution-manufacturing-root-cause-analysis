"""The production-line causal graph, as node and edge tables."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from manufacturing_root_cause_analysis import graph

INPUTS = ()
OUTPUTS = ("graph_nodes", "graph_edges")


@dataclass(frozen=True)
class Params:
    """Parameters for the causal graph."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the domain-knowledge causal graph as node and edge tables."""
    return {"graph_nodes": graph.nodes_table(), "graph_edges": graph.edges_table()}
