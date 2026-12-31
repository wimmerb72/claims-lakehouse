-- Date keys are YYYYMMDD, so the table can be rebuilt safely
USE CATALOG IDENTIFIER(:catalog);

CREATE OR REPLACE TABLE gold.dim_date AS
SELECT
    CAST(date_format(d, 'yyyyMMdd') AS INT) AS date_key,
    d                    AS full_date,
    year(d)              AS year_number,
    month(d)             AS month_number,
    date_format(d, 'MMMM') AS month_name,
    quarter(d)           AS quarter_number
FROM (
    SELECT explode(sequence(DATE'2025-01-01', DATE'2026-12-31')) AS d
)
UNION ALL
SELECT -99, NULL, NULL, NULL, 'Unknown', NULL;
