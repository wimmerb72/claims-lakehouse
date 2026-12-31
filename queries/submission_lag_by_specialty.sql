-- Days from service to submission, by specialty. Counted per claim.
WITH claim AS (
    SELECT DISTINCT
        f.claim_id,
        p.specialty,
        datediff(sub.full_date, svc.full_date) AS lag_days
    FROM claims_dev.gold.fact_claim_line AS f
    JOIN claims_dev.gold.dim_provider AS p
        ON p.provider_key = f.provider_key
    JOIN claims_dev.gold.dim_date AS svc
        ON svc.date_key = f.service_date_key
    JOIN claims_dev.gold.dim_date AS sub
        ON sub.date_key = f.submitted_date_key
)
SELECT
    specialty,
    COUNT(*) AS claims,
    ROUND(AVG(lag_days), 1) AS avg_lag_days,
    COUNT_IF(lag_days > 14) AS claims_over_14_days
FROM claim
GROUP BY specialty
ORDER BY avg_lag_days DESC;
