-- Member dimension, type 1. Existing members keep their key.
USE CATALOG IDENTIFIER(:catalog);

CREATE TABLE IF NOT EXISTS gold.dim_member (
    member_key BIGINT,
    member_id  STRING,
    birth_date DATE,
    payer_type STRING
);

-- Unknown row
INSERT INTO gold.dim_member
SELECT -99, 'Unknown', NULL, 'Unknown'
WHERE NOT EXISTS (
    SELECT 1 FROM gold.dim_member WHERE member_key = -99
);

-- New members get the next keys, changed members are updated
MERGE INTO gold.dim_member AS t
USING (
    WITH top_key AS (
        SELECT COALESCE(MAX(member_key), 0) AS max_key
        FROM gold.dim_member
        WHERE member_key > 0
    )
    SELECT
        COALESCE(
            d.member_key,
            k.max_key + ROW_NUMBER() OVER (
                PARTITION BY d.member_key IS NULL
                ORDER BY s.member_id
            )
        ) AS member_key,
        s.member_id,
        s.birth_date,
        s.payer_type
    FROM silver.member AS s
    LEFT JOIN gold.dim_member AS d
        ON d.member_id = s.member_id
    CROSS JOIN top_key AS k
) AS s
ON t.member_id = s.member_id
WHEN MATCHED AND NOT (
    t.birth_date <=> s.birth_date
    AND t.payer_type <=> s.payer_type
) THEN UPDATE SET
    birth_date = s.birth_date,
    payer_type = s.payer_type
WHEN NOT MATCHED THEN INSERT *;
