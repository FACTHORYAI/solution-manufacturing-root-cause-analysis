"""Explain one product's quality failure by attributing it to its root causes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import pyarrow as pa
from dowhy import gcm

from manufacturing_root_cause_analysis import graph
from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import PRODUCT_ATTRIBUTION

INPUTS = ("production_data", "product_record", "graph_edges")
OUTPUTS = ("product_attribution",)


@dataclass(frozen=True)
class Params:
    """Parameters for explaining one product."""

    target_node: str = "quality"
    random_state: int = 42


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return the attribution score of each node for the one product record."""
    records = inputs["product_record"].to_pylist()
    if len(records) != 1:
        message = f"product_record must have exactly one row; it has {len(records)}"
        raise ValueError(message)
    record = records[0]
    data = inputs["production_data"].drop(["id"]).to_pandas()
    if params.target_node not in data.columns:
        message = f"Parameter target_node {params.target_node!r} is not a column of production_data"
        raise ValueError(message)
    causal_graph = graph.build_graph(inputs["graph_edges"])
    scm = graph.fit_scm(causal_graph, data)
    anomaly_samples = pd.DataFrame([{key: value for key, value in record.items() if key != "id"}])
    gcm.config.disable_progress_bars()
    np.random.seed(params.random_state)
    attributions = gcm.attribute_anomalies(
        scm, target_node=params.target_node, anomaly_samples=anomaly_samples
    )
    rows = [
        {
            "product_id": int(record["id"]),
            "target_node": params.target_node,
            "node": node,
            "attribution": float(np.asarray(attributions[node]).ravel()[0]),
        }
        for node in sorted(causal_graph.nodes)
    ]
    return {
        "product_attribution": align(
            pa.Table.from_pylist(rows, schema=PRODUCT_ATTRIBUTION), PRODUCT_ATTRIBUTION
        )
    }
