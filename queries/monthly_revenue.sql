-- Billed, paid, denied and pending amounts by service month
SELECT
    d.year_number,
    d.month_number,
    SUM(f.billed_amount) AS billed_amount,
    SUM(f.paid_amount)   AS paid_amount,
    SUM(f.billed_amount) FILTER (WHERE s.claim_status = 'denied')
        AS denied_amount,
    SUM(f.billed_amount) FILTER (WHERE s.claim_status = 'pending')
        AS pending_amount
FROM claims_dev.gold.fact_claim_line AS f
JOIN claims_dev.gold.dim_date AS d
    ON d.date_key = f.service_date_key
JOIN claims_dev.gold.dim_claim_status AS s
    ON s.claim_status_key = f.claim_status_key
GROUP BY d.year_number, d.month_number
ORDER BY d.year_number, d.month_number;
