-- Defect rate per quality check over the production batch.
SELECT 'dimensions' AS quality_check,
       sum(dimensions) AS defects,
       count(*) AS products,
       avg(dimensions) AS defect_rate
FROM production_data
UNION ALL
SELECT 'torque_checks', sum(torque_checks), count(*), avg(torque_checks)
FROM production_data
UNION ALL
SELECT 'visual_inspection', sum(visual_inspection), count(*), avg(visual_inspection)
FROM production_data
UNION ALL
SELECT 'quality', sum(quality), count(*), avg(quality)
FROM production_data
ORDER BY quality_check
