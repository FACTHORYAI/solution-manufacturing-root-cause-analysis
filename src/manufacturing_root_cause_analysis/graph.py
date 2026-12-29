"""Domain knowledge of the production line and the structural causal model helpers."""

from __future__ import annotations

import networkx as nx
import pandas as pd
import pyarrow as pa
from dowhy import gcm

from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import GRAPH_EDGES, GRAPH_NODES

# Each node of the production-line graph, with the group it belongs to.
NODE_TYPES: dict[str, str] = {
    "raw_material": "input",
    "worker": "input",
    "machine": "input",
    "material": "input",
    "chamber_temperature_c": "chamber_condition",
    "chamber_humidity": "chamber_condition",
    "chamber_pressure_hpa": "chamber_condition",
    "position_alignment_mm": "measurement",
    "force_torque_n": "measurement",
    "temperature_c": "measurement",
    "dimensions": "quality_check",
    "torque_checks": "quality_check",
    "visual_inspection": "quality_check",
    "quality": "outcome",
}

# The domain-knowledge dependencies: each child with the parents that cause it.
DEPENDENCIES: dict[str, tuple[str, ...]] = {
    "position_alignment_mm": ("worker", "machine"),
    "force_torque_n": ("raw_material", "machine", "material"),
    "temperature_c": ("chamber_temperature_c", "chamber_humidity", "chamber_pressure_hpa"),
    "dimensions": ("position_alignment_mm", "force_torque_n"),
    "torque_checks": ("force_torque_n", "temperature_c"),
    "visual_inspection": ("temperature_c",),
    "quality": ("dimensions", "torque_checks", "visual_inspection"),
}


def nodes_table() -> pa.Table:
    """Return the graph's nodes as a table with their group."""
    rows = [{"node": node, "node_type": kind} for node, kind in sorted(NODE_TYPES.items())]
    return align(pa.Table.from_pylist(rows, schema=GRAPH_NODES), GRAPH_NODES)


def edges_table() -> pa.Table:
    """Return the domain-knowledge dependencies as a source-target edge table."""
    rows = [
        {"source": parent, "target": child}
        for child, parents in DEPENDENCIES.items()
        for parent in parents
    ]
    rows.sort(key=lambda row: (row["source"], row["target"]))
    return align(pa.Table.from_pylist(rows, schema=GRAPH_EDGES), GRAPH_EDGES)


def build_graph(edges: pa.Table) -> nx.DiGraph:
    """Build the directed causal graph from an edge table."""
    graph = nx.DiGraph()
    for row in edges.to_pylist():
        graph.add_edge(row["source"], row["target"])
    return graph


def fit_scm(graph: nx.DiGraph, data: pd.DataFrame) -> gcm.StructuralCausalModel:
    """Fit a structural causal model to the data over the given graph."""
    gcm.config.disable_progress_bars()
    scm = gcm.StructuralCausalModel(graph)
    gcm.auto.assign_causal_mechanisms(scm, data, quality=gcm.auto.AssignmentQuality.GOOD)
    gcm.fit(scm, data)
    return scm
