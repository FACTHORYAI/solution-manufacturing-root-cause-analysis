"""One smoke test per job, on the synthetic sample data."""

from __future__ import annotations

from pathlib import Path

import pyarrow.compute as pc
import pytest

from manufacturing_root_cause_analysis import io
from manufacturing_root_cause_analysis.config import Settings
from manufacturing_root_cause_analysis.jobs import REGISTRY
from manufacturing_root_cause_analysis.jobs.attribute_defects import Params as DefectParams
from manufacturing_root_cause_analysis.jobs.attribute_quality_drop import Params as DropParams
from manufacturing_root_cause_analysis.schemas import (
    DEFECT_ATTRIBUTIONS,
    DISCOVERED_EDGES,
    FEATURE_CORRELATIONS,
    GRAPH_EDGES,
    GRAPH_NODES,
    MODEL_MECHANISMS,
    PRODUCT_ATTRIBUTION,
    PRODUCTION_DATA,
    QUALITY_DROP_ATTRIBUTION,
    QUALITY_SUMMARY,
    ROOT_CAUSE_RANKING,
)

REPO = Path(__file__).resolve().parent.parent
SETTINGS = Settings(sample_dir=REPO / "data" / "sample", output_dir=REPO / "output")

SAMPLE_TABLES = (
    "production_data",
    "production_data_shifted",
    "product_record",
    "graph_nodes",
    "graph_edges",
    "model_mechanisms",
    "defect_attributions",
    "quality_drop_attribution",
    "product_attribution",
    "discovered_edges",
    "quality_summary",
    "feature_correlations",
    "root_cause_ranking",
)

# A 300-product slice keeps the DoWhy jobs fast in the smoke test.
SLICE_ROWS = 300


@pytest.fixture(scope="module")
def tables() -> dict[str, object]:
    return {name: io.read_table(name, SETTINGS) for name in SAMPLE_TABLES}


def run_job(name: str, inputs: dict, params=None):
    spec = REGISTRY[name]
    return spec.run(inputs=inputs, params=params if params is not None else spec.params_cls())


def test_generate_production_data(tables: dict) -> None:
    outputs = run_job("generate_production_data", {})
    data = outputs["production_data"]
    assert data.schema.equals(PRODUCTION_DATA)
    assert data.equals(tables["production_data"].select(PRODUCTION_DATA.names))
    assert data.num_rows == 1000


def test_build_causal_graph(tables: dict) -> None:
    outputs = run_job("build_causal_graph", {})
    assert outputs["graph_nodes"].schema.equals(GRAPH_NODES)
    assert outputs["graph_edges"].schema.equals(GRAPH_EDGES)
    assert outputs["graph_nodes"].equals(tables["graph_nodes"].select(GRAPH_NODES.names))
    assert outputs["graph_edges"].equals(tables["graph_edges"].select(GRAPH_EDGES.names))
    assert outputs["graph_nodes"].num_rows == 14
    assert outputs["graph_edges"].num_rows == 16


def test_fit_causal_model(tables: dict) -> None:
    production = tables["production_data"].slice(0, SLICE_ROWS)
    outputs = run_job(
        "fit_causal_model",
        {"production_data": production, "graph_edges": tables["graph_edges"]},
    )
    mechanisms = outputs["model_mechanisms"]
    assert mechanisms.schema.equals(MODEL_MECHANISMS)
    assert mechanisms.num_rows == 14
    assert all(row["mechanism"] for row in mechanisms.to_pylist())
    assert {row["node"] for row in mechanisms.to_pylist()} == set(
        tables["graph_nodes"].column("node").to_pylist()
    )


def test_attribute_defects(tables: dict) -> None:
    production = tables["production_data"].slice(0, SLICE_ROWS)
    outputs = run_job(
        "attribute_defects",
        {"production_data": production, "graph_edges": tables["graph_edges"]},
        DefectParams(max_products=2),
    )
    attributions = outputs["defect_attributions"]
    assert attributions.schema.equals(DEFECT_ATTRIBUTIONS)
    assert attributions.num_rows == 2 * 14
    defective_ids = set(
        production.filter(pc.equal(production["quality"], 1)).column("id").to_pylist()
    )
    assert {row["product_id"] for row in attributions.to_pylist()} <= defective_ids


def test_explain_product(tables: dict) -> None:
    production = tables["production_data"].slice(0, SLICE_ROWS)
    outputs = run_job(
        "explain_product",
        {
            "production_data": production,
            "product_record": tables["product_record"],
            "graph_edges": tables["graph_edges"],
        },
    )
    attribution = outputs["product_attribution"]
    assert attribution.schema.equals(PRODUCT_ATTRIBUTION)
    assert attribution.num_rows == 14
    assert {row["product_id"] for row in attribution.to_pylist()} == {
        tables["product_record"].column("id").to_pylist()[0]
    }


def test_attribute_quality_drop(tables: dict) -> None:
    production = tables["production_data"].slice(0, SLICE_ROWS)
    outputs = run_job(
        "attribute_quality_drop",
        {
            "production_data": production,
            "production_data_shifted": tables["production_data_shifted"],
            "graph_edges": tables["graph_edges"],
        },
        DropParams(num_bootstrap_resamples=2),
    )
    drop = outputs["quality_drop_attribution"]
    assert drop.schema.equals(QUALITY_DROP_ATTRIBUTION)
    assert drop.num_rows == 14
    rows = {row["node"]: row for row in drop.to_pylist()}
    assert rows["worker"]["estimate"] > 0
    assert all(row["ci_low"] <= row["ci_high"] for row in rows.values())


def test_causal_discovery(tables: dict) -> None:
    outputs = run_job("causal_discovery", {"production_data": tables["production_data"]})
    edges = outputs["discovered_edges"]
    assert edges.schema.equals(DISCOVERED_EDGES)
    assert edges.equals(tables["discovered_edges"].select(DISCOVERED_EDGES.names))
    assert edges.num_rows > 0


def test_quality_summary(tables: dict) -> None:
    outputs = run_job("quality_summary", {"production_data": tables["production_data"]})
    summary = outputs["quality_summary"]
    assert summary.schema.equals(QUALITY_SUMMARY)
    assert summary.equals(tables["quality_summary"].select(QUALITY_SUMMARY.names))
    rows = {row["quality_check"]: row for row in summary.to_pylist()}
    assert rows["quality"]["defects"] == 63
    assert rows["quality"]["defect_rate"] == pytest.approx(0.063)

    correlations = outputs["feature_correlations"]
    assert correlations.schema.equals(FEATURE_CORRELATIONS)
    assert correlations.equals(tables["feature_correlations"].select(FEATURE_CORRELATIONS.names))
    assert correlations.num_rows == 13


def test_root_cause_ranking(tables: dict) -> None:
    outputs = run_job("root_cause_ranking", {"defect_attributions": tables["defect_attributions"]})
    ranking = outputs["root_cause_ranking"]
    assert ranking.schema.equals(ROOT_CAUSE_RANKING)
    expected = tables["root_cause_ranking"].select(ROOT_CAUSE_RANKING.names)
    assert ranking.num_rows == expected.num_rows == 14
    assert [row["root_cause"] for row in ranking.to_pylist()] == [
        row["root_cause"] for row in expected.to_pylist()
    ]
    for got, want in zip(ranking.to_pylist(), expected.to_pylist(), strict=True):
        assert got["mean_attribution"] == pytest.approx(want["mean_attribution"])
        assert got["mean_absolute_attribution"] == pytest.approx(want["mean_absolute_attribution"])
        assert got["products"] == want["products"]
        assert got["top_cause_products"] == want["top_cause_products"]
    scores = [row["mean_absolute_attribution"] for row in ranking.to_pylist()]
    assert scores == sorted(scores, reverse=True)


def test_invalid_parameters_are_named(tables: dict) -> None:
    with pytest.raises(ValueError, match="p_worker"):
        run_job(
            "generate_production_data",
            {},
            REGISTRY["generate_production_data"].params_cls(p_worker=1.5),
        )
    with pytest.raises(ValueError, match="max_products"):
        run_job(
            "attribute_defects",
            {"production_data": tables["production_data"], "graph_edges": tables["graph_edges"]},
            DefectParams(max_products=0),
        )
    with pytest.raises(ValueError, match="product_record"):
        run_job(
            "explain_product",
            {
                "production_data": tables["production_data"],
                "product_record": tables["production_data"].slice(0, 2),
                "graph_edges": tables["graph_edges"],
            },
        )
