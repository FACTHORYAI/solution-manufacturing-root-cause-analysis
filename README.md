<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/FACTHORYAI/.github/main/brand/word-mark-only-mono.svg">
    <img alt="Facthory" src="https://raw.githubusercontent.com/FACTHORYAI/.github/main/brand/word-mark-only.svg" width="360">
  </picture>
</p>

# Manufacturing Root Cause Analysis

Trace manufacturing defects and quality drops to their root causes with causal analysis, as tables in Facthory.

![Licence: Apache-2.0](https://img.shields.io/badge/licence-Apache--2.0-blue) ![Runs on Facthory](https://img.shields.io/badge/runs%20on-Facthory-1f6feb) ![Status: install coming](https://img.shields.io/badge/status-install%20coming-lightgrey)

> **Install coming.** This is a Facthory solution: its data, analysis code, agent skill and starting pages load into a Facthory workspace as a ready project. Installing from this page is not available yet; this repository is being prepared for it.

## What it does

Trace manufacturing defects and quality drops to their root causes with causal analysis, as tables in Facthory.

## How it will work in Facthory

- You install it into a workspace and get a project: sample data, the analysis, the agent's instructions and starting pages.
- Its results are tables and pages in your workspace, so you can query them, chart them and ask the agent about them, inside your permissions.
- Sample data in this repository is synthetic or openly licensed. No real data.

## Not for operational decisions

This is software for research and analytics. It is not a production control system and must not be used to make operational, quality or safety decisions on its own. Results can be wrong; a qualified person reviews them.

## Licence

Apache-2.0. See [LICENSE](LICENSE). "Facthory" and the Facthory logo are trademarks of their owner and are not covered by that licence.

## Jobs

| Job | What it does | Inputs | Outputs |
| --- | --- | --- | --- |
| `generate_production_data` | Generates a seeded synthetic production-line batch with three quality checks | — | `production_data` |
| `build_causal_graph` | The production-line causal graph as node and edge tables | — | `graph_nodes`, `graph_edges` |
| `fit_causal_model` | Fits a structural causal model and reports the mechanism per node | `production_data`, `graph_edges` | `model_mechanisms` |
| `attribute_defects` | Attributes a bounded sample of defective products to the nodes that explain their failure | `production_data`, `graph_edges` | `defect_attributions` |
| `attribute_quality_drop` | Attributes a change in defect rate between two batches to root causes, with bootstrap intervals | `production_data`, `production_data_shifted`, `graph_edges` | `quality_drop_attribution` |
| `explain_product` | Explains one product's quality failure by attributing it to root causes | `production_data`, `product_record`, `graph_edges` | `product_attribution` |
| `causal_discovery` | Discovers the causal graph from the production data with the PC algorithm | `production_data` | `discovered_edges` |
| `quality_summary` | Defect rates per quality check and the correlation of each feature with quality | `production_data` | `quality_summary`, `feature_correlations` |
| `root_cause_ranking` | Ranks the nodes by how strongly they attribute the defects | `defect_attributions` | `root_cause_ranking` |

The causal jobs use DoWhy's graphical causal models and NetworkX; the summaries run as DuckDB SQL. Named measures live in `metrics/`.

## Data

The sample tables in `data/sample/` are synthetic and openly licensed (CC0-1.0): `production_data`, `production_data_shifted`, `product_record`, the graph and model tables, the attribution tables and the summaries. See [data/README.md](data/README.md) for one row per file with origin and licence. No real factory or product data.

## Run it locally

```
uv sync
uv run python -m manufacturing_root_cause_analysis generate_production_data
uv run python -m manufacturing_root_cause_analysis build_causal_graph
uv run python -m manufacturing_root_cause_analysis fit_causal_model
uv run python -m manufacturing_root_cause_analysis attribute_defects
uv run python -m manufacturing_root_cause_analysis root_cause_ranking
uv run pytest
```

`uv run python -m manufacturing_root_cause_analysis --help` lists every job; each job has its own `--help`. The generator takes `--n-records`, `--seed` and `--p-worker`; the attribution jobs take `--target-node` and `--max-products` or `--num-bootstrap-resamples`; `causal_discovery` takes `--alpha`. Same inputs and parameters give the same outputs.

Correlation is not causation: `feature_correlations` shows the quality checks correlate most with the quality flag because they are its symptoms, while `defect_attributions` and `root_cause_ranking` attribute the failure through the causal graph to the nodes that cause it.

