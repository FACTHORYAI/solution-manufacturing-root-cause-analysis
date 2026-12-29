"""Attribute the defective products to the root causes of their quality failure."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import pyarrow as pa
from dowhy import gcm

from manufacturing_root_cause_analysis import graph
from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import DEFECT_ATTRIBUTIONS

INPUTS = ("production_data", "graph_edges")
OUTPUTS = ("defect_attributions",)


@dataclass(frozen=True)
class Params:
    """Parameters for defect attribution."""

    max_products: int = 6
    target_node: str = "quality"
    random_state: int = 42


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return per-product attribution scores for a bounded sample of defective products."""
    if params.max_products < 1:
        message = f"Parameter max_products is {params.max_products}; it must be at least 1"
        raise ValueError(message)
    production = inputs["production_data"]
    if params.target_node not in production.column_names:
        message = f"Parameter target_node {params.target_node!r} is not a column of production_data"
        raise ValueError(message)
    data = production.drop(["id"]).to_pandas()
    causal_graph = graph.build_graph(inputs["graph_edges"])
    scm = graph.fit_scm(causal_graph, data)
    defects = _select_defects(production, params.max_products)
    if not defects:
        empty = pa.Table.from_pylist([], schema=DEFECT_ATTRIBUTIONS)
        return {"defect_attributions": align(empty, DEFECT_ATTRIBUTIONS)}

    anomaly_samples = pd.DataFrame(defects).drop(columns=["id"])
    gcm.config.disable_progress_bars()
    np.random.seed(params.random_state)
    attributions = gcm.attribute_anomalies(
        scm, target_node=params.target_node, anomaly_samples=anomaly_samples
    )
    rows = []
    for position, defect in enumerate(defects):
        for node in sorted(causal_graph.nodes):
            rows.append(
                {
                    "product_id": int(defect["id"]),
                    "target_node": params.target_node,
                    "node": node,
                    "attribution": float(np.asarray(attributions[node]).ravel()[position]),
                }
            )
    return {
        "defect_attributions": align(
            pa.Table.from_pylist(rows, schema=DEFECT_ATTRIBUTIONS), DEFECT_ATTRIBUTIONS
        )
    }


def _select_defects(production: pa.Table, max_products: int) -> list[dict]:
    """Pick one defective product per failing quality check, then fill by product id."""
    rows = production.to_pylist()
    chosen: list[dict] = []
    chosen_ids: set[int] = set()
    for check in ("dimensions", "torque_checks", "visual_inspection"):
        for row in rows:
            if row[check] == 1 and row["id"] not in chosen_ids:
                chosen.append(row)
                chosen_ids.add(row["id"])
                break
    for row in rows:
        if len(chosen) >= max_products:
            break
        if row["quality"] == 1 and row["id"] not in chosen_ids:
            chosen.append(row)
            chosen_ids.add(row["id"])
    return chosen[:max_products]
