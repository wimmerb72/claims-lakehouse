# claims-lakehouse

Medallion lakehouse on synthetic healthcare claims data, built on Databricks and deployed with Declarative Automation Bundles.

All data is generated. The claims model is generic and is not based on any vendor or client schema.

## Status

Generator, bronze and silver are built. The first goal is one slice from generated data through bronze and silver to one gold fact table.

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
| `tests/` | Data and unit tests |
| `docs/` | Design decisions |

## Deploy

Requires the Databricks CLI, version 1.0 or later, signed in to a workspace.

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
