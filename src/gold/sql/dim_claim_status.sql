-- Claim status dimension. Existing statuses keep their key.
USE CATALOG IDENTIFIER(:catalog);

CREATE TABLE IF NOT EXISTS gold.dim_claim_status (
    claim_status_key BIGINT,
    claim_status     STRING
);

-- Unknown row
INSERT INTO gold.dim_claim_status
SELECT -99, 'Unknown'
WHERE NOT EXISTS (
    SELECT 1 FROM gold.dim_claim_status WHERE claim_status_key = -99
);

-- Add statuses not seen before
MERGE INTO gold.dim_claim_status AS t
USING (
    WITH top_key AS (
        SELECT COALESCE(MAX(claim_status_key), 0) AS max_key
        FROM gold.dim_claim_status
        WHERE claim_status_key > 0
    ),
    new_status AS (
        SELECT DISTINCT claim_status
        FROM silver.claim
        WHERE claim_status NOT IN (
            SELECT claim_status FROM gold.dim_claim_status
        )
    )
    SELECT
        k.max_key + ROW_NUMBER() OVER (ORDER BY n.claim_status)
            AS claim_status_key,
        n.claim_status
    FROM new_status AS n
    CROSS JOIN top_key AS k
) AS s
ON t.claim_status = s.claim_status
WHEN NOT MATCHED THEN INSERT *;
