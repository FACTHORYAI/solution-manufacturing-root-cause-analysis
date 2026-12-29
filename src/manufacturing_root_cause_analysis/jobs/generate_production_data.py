"""Generate a seeded synthetic production-line batch with quality checks."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pyarrow as pa

from manufacturing_root_cause_analysis.jobs._duck import align
from manufacturing_root_cause_analysis.schemas import PRODUCTION_DATA

INPUTS = ()
OUTPUTS = ("production_data",)


@dataclass(frozen=True)
class Params:
    """Parameters for the production-line data generator."""

    n_records: int = 1000
    seed: int = 1
    p_worker: float = 0.75


def run(inputs: dict[str, pa.Table], params: Params) -> dict[str, pa.Table]:
    """Return one seeded batch of production records with their quality checks."""
    if params.n_records < 1:
        message = f"Parameter n_records is {params.n_records}; it must be at least 1"
        raise ValueError(message)
    if not 0.0 < params.p_worker < 1.0:
        message = f"Parameter p_worker is {params.p_worker}; it must be between 0 and 1"
        raise ValueError(message)
    rng = np.random.default_rng(params.seed)
    n_records = params.n_records
    raw_material = rng.choice([0, 1], size=n_records, p=[0.75, 0.25]).astype(np.int32)
    material = rng.choice([0, 1], size=n_records, p=[0.75, 0.25]).astype(np.int32)
    worker = rng.choice([0, 1], size=n_records, p=[params.p_worker, 1 - params.p_worker]).astype(
        np.int32
    )
    machine = rng.choice([0, 1], size=n_records, p=[0.75, 0.25]).astype(np.int32)
    chamber_temperature = rng.normal(20.0, 5.0, n_records)
    chamber_humidity = rng.normal(0.5, 0.1, n_records)
    chamber_pressure = rng.normal(1013.25, 15.0, n_records)
    position_alignment = (
        0.1
        + rng.normal(0.0, 0.005, n_records)
        + np.abs(rng.normal(0.1, 0.01, n_records)) * worker
        + np.abs(rng.normal(0.1, 0.01, n_records)) * machine
    )
    force_torque = (
        500.0
        + rng.normal(0.0, 25.0, n_records)
        + np.abs(rng.normal(50.0, 5.0, n_records)) * raw_material
        + np.abs(rng.normal(50.0, 5.0, n_records)) * material
        + np.abs(rng.normal(50.0, 5.0, n_records)) * machine
    )
    temperature = (
        1250.0
        + rng.normal(0.0, 20.0, n_records)
        + np.abs(rng.normal(415.0, 41.5, n_records)) * ((chamber_temperature - 20.0) / 20.0)
        - np.abs(rng.normal(415.0, 41.5, n_records)) * ((chamber_humidity - 0.5) / 0.5)
        - np.abs(rng.normal(415.0, 41.5, n_records)) * ((chamber_pressure - 1013.25) / 1013.25)
    )
    dimension_score = (position_alignment - 0.1) / 0.1 - (force_torque - 500.0) / 500.0
    dimensions = np.where(dimension_score > 2.0, (rng.random(n_records) < 0.95).astype(int), 0)
    torque_score = (force_torque - 500.0) / 500.0 + (temperature - 1250.0) / 1250.0
    torque_checks = np.where(torque_score < -0.175, (rng.random(n_records) < 0.95).astype(int), 0)
    visual_inspection = np.where(
        temperature > 1550.0, (rng.random(n_records) < 0.95).astype(int), 0
    )
    quality = ((dimensions + torque_checks + visual_inspection) > 0).astype(np.int32)
    rows = [
        {
            "id": int(index + 1),
            "raw_material": int(raw_material[index]),
            "worker": int(worker[index]),
            "machine": int(machine[index]),
            "material": int(material[index]),
            "chamber_temperature_c": float(chamber_temperature[index]),
            "chamber_humidity": float(chamber_humidity[index]),
            "chamber_pressure_hpa": float(chamber_pressure[index]),
            "position_alignment_mm": float(position_alignment[index]),
            "force_torque_n": float(force_torque[index]),
            "temperature_c": float(temperature[index]),
            "dimensions": int(dimensions[index]),
            "torque_checks": int(torque_checks[index]),
            "visual_inspection": int(visual_inspection[index]),
            "quality": int(quality[index]),
        }
        for index in range(n_records)
    ]
    return {
        "production_data": align(
            pa.Table.from_pylist(rows, schema=PRODUCTION_DATA), PRODUCTION_DATA
        )
    }
