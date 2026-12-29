# Manufacturing Root Cause Analysis

Trace manufacturing defects and quality drops to their root causes with causal analysis.

## Start here

1. Look at the sample tables in `data/sample` (synthetic): `production_data` holds 1,000 production records with three measurements and three quality checks.
2. Follow the pipeline: `build_causal_graph` gives the domain-knowledge graph, `fit_causal_model` fits the structural causal model, and the attribution jobs explain defects and quality drops.
3. Ask a question:

| Question | Job |
| --- | --- |
| What is the defect rate, and per check? | `quality_summary` |
| Which root causes drive the defects? | `attribute_defects`, then `root_cause_ranking` |
| Why did this product fail? | `explain_product` |
| Why did a batch get worse? | `attribute_quality_drop` |
| What graph do the data alone suggest? | `causal_discovery` |
| What correlates with quality? | `quality_summary` (`feature_correlations`) |

Named measures for the defect rate, the top root cause and the worker's share of the drop live in `metrics/`.

## Notes

- The sample data is synthetic; real factory data never enters this project.
- Attributions depend on the causal graph, which encodes domain knowledge: a missing edge changes the answer.
- Correlation is not causation: the quality checks correlate most with the quality flag because they are its symptoms, not its causes.
- Results are for research and analytics, not operational, quality or safety decisions on their own.
