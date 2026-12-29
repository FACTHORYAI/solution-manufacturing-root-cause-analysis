-- Share of the production batch that fails the overall quality check.
SELECT avg(quality) AS defect_rate
FROM production_data
