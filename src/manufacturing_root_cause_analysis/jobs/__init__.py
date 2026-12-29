"""The jobs of this solution: plain functions from named tables to named tables."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import pyarrow as pa

from manufacturing_root_cause_analysis.jobs import (
    attribute_defects,
    attribute_quality_drop,
    build_causal_graph,
    causal_discovery,
    explain_product,
    fit_causal_model,
    generate_production_data,
    quality_summary,
    root_cause_ranking,
)


@dataclass(frozen=True)
class JobSpec:
    """One job: its callable, its parameter class and its input and output tables."""

    name: str
    description: str
    run: Callable[..., dict[str, pa.Table]]
    params_cls: type
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]


REGISTRY: dict[str, JobSpec] = {
    spec.name: spec
    for spec in (
        JobSpec(
            name="generate_production_data",
            description="Generate a seeded synthetic production-line batch with quality checks.",
            run=generate_production_data.run,
            params_cls=generate_production_data.Params,
            inputs=generate_production_data.INPUTS,
            outputs=generate_production_data.OUTPUTS,
        ),
        JobSpec(
            name="build_causal_graph",
            description="The production-line causal graph, as node and edge tables.",
            run=build_causal_graph.run,
            params_cls=build_causal_graph.Params,
            inputs=build_causal_graph.INPUTS,
            outputs=build_causal_graph.OUTPUTS,
        ),
        JobSpec(
            name="fit_causal_model",
            description="Fit a structural causal model and report the mechanism per node.",
            run=fit_causal_model.run,
            params_cls=fit_causal_model.Params,
            inputs=fit_causal_model.INPUTS,
            outputs=fit_causal_model.OUTPUTS,
        ),
        JobSpec(
            name="attribute_defects",
            description="Attribute the defective products to the root causes of their failure.",
            run=attribute_defects.run,
            params_cls=attribute_defects.Params,
            inputs=attribute_defects.INPUTS,
            outputs=attribute_defects.OUTPUTS,
        ),
        JobSpec(
            name="attribute_quality_drop",
            description="Attribute a change in defect rate between two batches to root causes.",
            run=attribute_quality_drop.run,
            params_cls=attribute_quality_drop.Params,
            inputs=attribute_quality_drop.INPUTS,
            outputs=attribute_quality_drop.OUTPUTS,
        ),
        JobSpec(
            name="explain_product",
            description="Explain one product's quality failure by attributing it to root causes.",
            run=explain_product.run,
            params_cls=explain_product.Params,
            inputs=explain_product.INPUTS,
            outputs=explain_product.OUTPUTS,
        ),
        JobSpec(
            name="causal_discovery",
            description="Discover the causal graph from the production data with the PC algorithm.",
            run=causal_discovery.run,
            params_cls=causal_discovery.Params,
            inputs=causal_discovery.INPUTS,
            outputs=causal_discovery.OUTPUTS,
        ),
        JobSpec(
            name="quality_summary",
            description="Defect rates per quality check and the correlation of each feature.",
            run=quality_summary.run,
            params_cls=quality_summary.Params,
            inputs=quality_summary.INPUTS,
            outputs=quality_summary.OUTPUTS,
        ),
        JobSpec(
            name="root_cause_ranking",
            description="Rank the nodes by how strongly they attribute the defects.",
            run=root_cause_ranking.run,
            params_cls=root_cause_ranking.Params,
            inputs=root_cause_ranking.INPUTS,
            outputs=root_cause_ranking.OUTPUTS,
        ),
    )
}


def param_values(spec: JobSpec, args: Any) -> Any:
    """Build the job's Params instance from parsed command-line arguments."""
    values = {
        field.name: getattr(args, field.name)
        for field in spec.params_cls.__dataclass_fields__.values()
    }
    return spec.params_cls(**values)
