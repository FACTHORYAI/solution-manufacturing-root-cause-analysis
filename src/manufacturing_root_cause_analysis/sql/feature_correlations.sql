-- Pearson correlation of each feature with the quality outcome. Correlation shows what
-- moves together with the defect, not what causes it.
SELECT 'raw_material' AS feature, corr(raw_material, quality) AS correlation_with_quality
FROM production_data
UNION ALL
SELECT 'worker', corr(worker, quality) FROM production_data
UNION ALL
SELECT 'machine', corr(machine, quality) FROM production_data
UNION ALL
SELECT 'material', corr(material, quality) FROM production_data
UNION ALL
SELECT 'chamber_temperature_c', corr(chamber_temperature_c, quality) FROM production_data
UNION ALL
SELECT 'chamber_humidity', corr(chamber_humidity, quality) FROM production_data
UNION ALL
SELECT 'chamber_pressure_hpa', corr(chamber_pressure_hpa, quality) FROM production_data
UNION ALL
SELECT 'position_alignment_mm', corr(position_alignment_mm, quality) FROM production_data
UNION ALL
SELECT 'force_torque_n', corr(force_torque_n, quality) FROM production_data
UNION ALL
SELECT 'temperature_c', corr(temperature_c, quality) FROM production_data
UNION ALL
SELECT 'dimensions', corr(dimensions, quality) FROM production_data
UNION ALL
SELECT 'torque_checks', corr(torque_checks, quality) FROM production_data
UNION ALL
SELECT 'visual_inspection', corr(visual_inspection, quality) FROM production_data
ORDER BY correlation_with_quality DESC, feature
