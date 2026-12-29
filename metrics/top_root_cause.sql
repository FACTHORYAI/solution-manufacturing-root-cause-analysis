-- The node with the strongest mean absolute attribution over the defective products.
SELECT root_cause,
       mean_absolute_attribution
FROM root_cause_ranking
ORDER BY mean_absolute_attribution DESC, root_cause
LIMIT 1
