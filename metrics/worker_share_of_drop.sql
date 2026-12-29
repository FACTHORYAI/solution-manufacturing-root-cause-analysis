-- The worker's estimated share of the defect-rate change between the two batches.
SELECT estimate AS worker_share_of_drop,
       ci_low,
       ci_high
FROM quality_drop_attribution
WHERE node = 'worker'
