# Sample data

Every file below is synthetic, generated for this repository from a seeded generator
that simulates a manufacturing production line; no real factory or product data.
Licence: CC0-1.0. The folder is about 120 KB in total, far under the 5 MB per file and
20 MB per folder limits.

| File | What it is | Where it came from | Licence | Synthetic |
| --- | --- | --- | --- | --- |
| `production_data.parquet` | 1,000 production records: material, worker, machine and chamber settings, three measurements, three quality checks and the overall quality flag | `generate_production_data` | CC0-1.0 | yes |
| `production_data_shifted.parquet` | 100 production records from a batch with a different worker mix, for the quality-drop attribution | `generate_production_data` (p_worker=0.25) | CC0-1.0 | yes |
| `product_record.parquet` | One defective product, for the single-product explanation | `production_data` | CC0-1.0 | yes |
| `graph_nodes.parquet` | The 14 nodes of the production-line causal graph with their group | `build_causal_graph` | CC0-1.0 | yes |
| `graph_edges.parquet` | The 16 domain-knowledge dependencies of the causal graph | `build_causal_graph` | CC0-1.0 | yes |
| `model_mechanisms.parquet` | The fitted mechanism and prediction model per graph node | `fit_causal_model` | CC0-1.0 | yes |
| `defect_attributions.parquet` | Per-product attribution score of each node for a sample of defective products | `attribute_defects` | CC0-1.0 | yes |
| `quality_drop_attribution.parquet` | Each node's share of the defect-rate change between the two batches, with a bootstrap interval | `attribute_quality_drop` | CC0-1.0 | yes |
| `product_attribution.parquet` | Attribution score of each node for the one product record | `explain_product` | CC0-1.0 | yes |
| `discovered_edges.parquet` | The edges the PC algorithm discovers from the production data | `causal_discovery` | CC0-1.0 | yes |
| `quality_summary.parquet` | Defect count and rate per quality check | `quality_summary` | CC0-1.0 | yes |
| `feature_correlations.parquet` | Pearson correlation of each feature with the quality flag | `quality_summary` | CC0-1.0 | yes |
| `root_cause_ranking.parquet` | Nodes ranked by how strongly they attribute the defects | `root_cause_ranking` | CC0-1.0 | yes |

The generator follows the production-line scenario of the original accelerator: raw
material, worker, machine and material settings feed `position_alignment_mm`,
`force_torque_n` and `temperature_c`; those feed the three quality checks; the checks
feed the overall `quality` flag. Units are in the column names: millimetres for the
alignment, newtons for the force, degrees Celsius for the temperatures, hectopascals
for the pressure, and a fraction for the humidity.

The original accelerator's notebooks and data are distributed under the Databricks
licence, which does not permit reuse outside the Databricks platform. This repository
ships its own generator, graph and synthetic sample instead.
