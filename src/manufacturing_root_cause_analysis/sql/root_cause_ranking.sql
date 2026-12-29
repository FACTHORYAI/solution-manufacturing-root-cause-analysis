-- Rank the nodes by how strongly they attribute the defects: mean attribution, mean
-- absolute attribution, and how often a node is the top-attributed cause of a product.
WITH ranked AS (
    SELECT product_id,
           node,
           row_number() OVER (
               PARTITION BY product_id ORDER BY abs(attribution) DESC, node
           ) AS position
    FROM defect_attributions
)
SELECT d.node AS root_cause,
       avg(d.attribution) AS mean_attribution,
       avg(abs(d.attribution)) AS mean_absolute_attribution,
       count(DISTINCT d.product_id) AS products,
       count(DISTINCT CASE WHEN r.position = 1 THEN d.product_id END) AS top_cause_products
FROM defect_attributions AS d
JOIN ranked AS r
    ON r.product_id = d.product_id
   AND r.node = d.node
GROUP BY d.node
ORDER BY mean_absolute_attribution DESC, root_cause
