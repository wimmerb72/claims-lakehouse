-- Provider dimension, type 1. Existing providers keep their key.
USE CATALOG IDENTIFIER(:catalog);

CREATE TABLE IF NOT EXISTS gold.dim_provider (
    provider_key BIGINT,
    provider_id  STRING,
    specialty    STRING
);

-- Unknown row
INSERT INTO gold.dim_provider
SELECT -99, 'Unknown', 'Unknown'
WHERE NOT EXISTS (
    SELECT 1 FROM gold.dim_provider WHERE provider_key = -99
);

-- New providers get the next keys, changed providers are updated
MERGE INTO gold.dim_provider AS t
USING (
    WITH top_key AS (
        SELECT COALESCE(MAX(provider_key), 0) AS max_key
        FROM gold.dim_provider
        WHERE provider_key > 0
    )
    SELECT
        COALESCE(
            d.provider_key,
            k.max_key + ROW_NUMBER() OVER (
                PARTITION BY d.provider_key IS NULL
                ORDER BY s.provider_id
            )
        ) AS provider_key,
        s.provider_id,
        s.specialty
    FROM silver.provider AS s
    LEFT JOIN gold.dim_provider AS d
        ON d.provider_id = s.provider_id
    CROSS JOIN top_key AS k
) AS s
ON t.provider_id = s.provider_id
WHEN MATCHED AND NOT (t.specialty <=> s.specialty)
    THEN UPDATE SET specialty = s.specialty
WHEN NOT MATCHED THEN INSERT *;
