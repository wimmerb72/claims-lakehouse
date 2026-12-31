-- One row per claim line.
-- CREATE OR REPLACE is atomic, so a failed load keeps the old rows.
USE CATALOG IDENTIFIER(:catalog);

CREATE OR REPLACE TABLE gold.fact_claim_line AS
SELECT
    CASE
        WHEN c.service_date BETWEEN '2025-01-01' AND '2026-12-31'
        THEN CAST(date_format(c.service_date, 'yyyyMMdd') AS INT)
        ELSE -99
    END AS service_date_key,
    CASE
        WHEN c.submitted_date BETWEEN '2025-01-01' AND '2026-12-31'
        THEN CAST(date_format(c.submitted_date, 'yyyyMMdd') AS INT)
        ELSE -99
    END AS submitted_date_key,
    COALESCE(m.member_key, -99)       AS member_key,
    COALESCE(p.provider_key, -99)     AS provider_key,
    COALESCE(s.claim_status_key, -99) AS claim_status_key,
    l.claim_id,
    l.line_number,
    l.procedure_code,
    l.billed_amount,
    l.paid_amount,
    current_timestamp() AS _gold_loaded_at
FROM silver.claim_line AS l
LEFT JOIN silver.claim AS c
    ON c.claim_id = l.claim_id
LEFT JOIN gold.dim_member AS m
    ON m.member_id = c.member_id
LEFT JOIN gold.dim_provider AS p
    ON p.provider_id = c.provider_id
LEFT JOIN gold.dim_claim_status AS s
    ON s.claim_status = c.claim_status;
