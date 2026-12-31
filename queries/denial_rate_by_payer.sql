-- Share of claims denied, by payer type. Counted per claim.
WITH claim AS (
    SELECT DISTINCT
        f.claim_id,
        m.payer_type,
        s.claim_status
    FROM claims_dev.gold.fact_claim_line AS f
    JOIN claims_dev.gold.dim_member AS m
        ON m.member_key = f.member_key
    JOIN claims_dev.gold.dim_claim_status AS s
        ON s.claim_status_key = f.claim_status_key
)
SELECT
    payer_type,
    COUNT(*) AS claims,
    COUNT_IF(claim_status = 'denied') AS denied_claims,
    ROUND(100 * COUNT_IF(claim_status = 'denied') / COUNT(*), 1)
        AS denial_rate_pct
FROM claim
GROUP BY payer_type
ORDER BY denial_rate_pct DESC;
