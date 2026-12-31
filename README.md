# claims-lakehouse

Medallion lakehouse on synthetic healthcare claims data, built on Databricks and deployed with Declarative Automation Bundles.

All data is generated. The claims model is generic and is not based on any vendor or client schema.

## What it does

```mermaid
flowchart LR
  G[Generator] --> V[CSV files in a volume]
  V --> B[Bronze]
  B --> S[Silver]
  S --> D[Gold star schema]
  C[Control table] -.-> B
  S -.-> Q[Quarantine]
```

## Where to look

| To see | Read |
|---|---|
| How I set team standards | [docs/STANDARDS.md](docs/STANDARDS.md) |
| How I review and mentor | [docs/CODE_REVIEW.md](docs/CODE_REVIEW.md) |
| Why it is built this way | [docs/DECISIONS.md](docs/DECISIONS.md) |
| Gold model in SQL | [src/gold/sql/](src/gold/sql/) |
| Revenue cycle queries | [queries/](queries/) |
| Reconciliation checks | [src/gold/check_gold.py](src/gold/check_gold.py) |

## Gold model

`fact_claim_line` holds one row per claim line, with billed and paid amounts. It joins to `dim_date` (service and submitted dates), `dim_member`, `dim_provider` and `dim_claim_status`.

## Not built yet

- The prod target has not been deployed.
- Loads are full copies, not incremental.
- No member history (SCD Type 2).
- No automated tests of the Spark loads outside the job's own checks.

## Layers

| Layer | Holds |
|---|---|
| bronze | Raw copies of the source files |
| silver | Clean, atomic business entities |
| gold | Kimball star schema for reporting |

## Layout

| Folder | Holds |
|---|---|
| `resources/` | Job definitions |
| `src/setup/` | Catalog and schema creation |
| `src/generate/` | Synthetic data generator |
| `src/bronze/`, `src/silver/`, `src/gold/` | Loads for each layer |
| `control/` | Control tables as code |
| `queries/` | Revenue cycle queries on gold |
| `tests/` | Generator unit tests |
| `docs/` | Standards, review guide and decisions |

## Deploy

Requires the Databricks CLI, version 1.0 or later, signed in to a workspace.

The gold scripts run on a SQL warehouse named `Serverless Starter Warehouse`. To use another, change the lookup in `databricks.yml`.

```
databricks bundle validate -t dev --profile <profile>
databricks bundle deploy -t dev --profile <profile>
databricks bundle run setup -t dev --profile <profile>
databricks bundle run generate -t dev --profile <profile>
databricks bundle run load -t dev --profile <profile>
```

## Tests

```
python -m unittest discover tests
```

CI (continuous integration: automated checks on each code change) uses GitHub Actions. It runs these tests on every pull request and on every push to `main`. It does not deploy to Databricks or run any jobs.
