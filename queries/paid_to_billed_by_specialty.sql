-- Paid as a share of billed on paid claims, by specialty
SELECT
    p.specialty,
    SUM(f.billed_amount) AS billed_amount,
    SUM(f.paid_amount)   AS paid_amount,
    ROUND(100 * SUM(f.paid_amount) / SUM(f.billed_amount), 1)
        AS paid_to_billed_pct
FROM claims_dev.gold.fact_claim_line AS f
JOIN claims_dev.gold.dim_provider AS p
    ON p.provider_key = f.provider_key
JOIN claims_dev.gold.dim_claim_status AS s
    ON s.claim_status_key = f.claim_status_key
WHERE s.claim_status = 'paid'
GROUP BY p.specialty
ORDER BY paid_to_billed_pct DESC;
