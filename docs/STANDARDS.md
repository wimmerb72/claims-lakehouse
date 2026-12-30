# Engineering standards

The rules this repo is built to. Reasons for specific choices are in [DECISIONS.md](DECISIONS.md).

## Layers

- **Bronze** copies the source as strings and adds load metadata. No business rules.
- **Silver** types, deduplicates and validates at atomic grain. No aggregates, report groupings or "Unknown" labels.
- **Gold** is a Kimball star schema.

## Naming

- snake_case everywhere.
- Dates end in `_date`, timestamps in `_at`, booleans start with `is_` or `has_`.
- `dim_` and `fact_` prefixes in gold only.

## Ingestion

- Control tables decide what loads. The rows live in `control/`, not in hand edits to the table.
- Add an entity as `dev`, release it by changing the row to `prod`, retire it with `is_active`. Never delete a row.
- Every bronze load writes a log row.

## Silver

- One row per natural key, plus a deterministic surrogate key.
- Rows that fail a key or domain check go to a quarantine table with a reason.
- Money is DECIMAL.
- Every entity carries `_source_system`, `_bronze_record_id`, `_source_updated_at`, `_silver_processed_at` and `_record_hash`.

## Gold

- Facts hold keys, measures, degenerate IDs and load metadata.
- Keys are never NULL. Missing or unmatched is -99, and every dimension has a -99 row.
- Dimensions keep their keys across loads and are never truncated.
- Date keys are YYYYMMDD.

## Reliability

- Loads can be rerun safely.
- A job runs one instance at a time.
- A layer is checked against the one below it, and the job fails when they differ.
