"""Rank the nodes by how strongly they attribute the defects."""

from __future__ import annotations

from dataclasses import dataclass

import pyarrow as pa

from manufacturing_root_cause_analysis import io
from manufacturing_root_cause_analysis.jobs._duck import align, run_query
from manufacturing_root_cause_analysis.schemas import ROOT_CAUSE_RANKING

INPUTS = ("defect_attributions",)
OUTPUTS = ("root_cause_ranking",)


@dataclass(frozen=True)
class Params:
    """Parameters for the root-cause ranking."""


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return each node's mean attribution and how often it is a product's top cause."""
    table = run_query(io.read_sql("root_cause_ranking"), inputs)
    return {"root_cause_ranking": align(table, ROOT_CAUSE_RANKING)}
