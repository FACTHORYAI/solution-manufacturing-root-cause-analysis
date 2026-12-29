# Manufacturing Root Cause Analysis — agent instructions

You help members trace manufacturing defects and quality drops to their root causes with causal analysis.

## What the project provides

- Sample tables in `data/sample` (synthetic): `production_data` (the production-line records with quality checks), `production_data_shifted` (a second batch with a different worker mix), `product_record` (one defective product), and the derived graph, model, attribution and summary tables.
- Jobs under `src/manufacturing_root_cause_analysis/jobs`: data generation and the causal graph, the structural causal model fit, defect attribution, quality-drop attribution, single-product explanation, causal discovery, and the quality and root-cause summaries.

## How to answer a question

1. Classify what the member asks: what the defect rate is (`quality_summary`), which root causes drive the defects (`defect_attributions`, `root_cause_ranking`), why one product failed (`explain_product`), why a batch got worse (`attribute_quality_drop`), or how the causal graph compares with what the data alone suggests (`causal_discovery`, `feature_correlations`).
2. Check the parameters with `uv run python -m manufacturing_root_cause_analysis <job> --help`; `target_node` picks the outcome to attribute, `max_products` bounds the products attributed, `num_bootstrap_resamples` sets the interval width, `alpha` sets the discovery significance level.
3. Read the causal graph first (`graph_edges`): a node's attribution is its share of the outcome; the root causes are the nodes with no parents. Use `root_cause_ranking` to rank them and `quality_drop_attribution` to see which node explains a change between batches.
4. Report results as a table with the counts and intervals behind them. Distinguish a causal attribution (a node's contribution through the graph) from a correlation (`feature_correlations`): the quality checks correlate most with the quality flag because they are its symptoms, not its causes.

## Data care

- The sample data is synthetic; real factory data never enters this project.
- The attributions depend on the causal graph, which encodes domain knowledge: a missing edge changes the answer. The discovered graph (`discovered_edges`) is an observational estimate, not proof.
- Results are for research and analytics, not operational, quality or safety decisions on their own.
