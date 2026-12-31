# Design decisions

## Environments are split by catalog

Dev and prod use the catalogs `claims_dev` and `claims_prod` in one workspace. Separate workspaces would be preferred, but Databricks Free Edition provides one.

## Synthetic data only

All data is generated, so the repo can be public and anyone can run it.

## Generic claims model

Table and column names are generic claims concepts, not taken from any vendor or client system.

## Serverless compute

Jobs run on serverless, which is what Free Edition provides.

## Invented procedure codes

Procedure codes are placeholders such as `PROC001`. CPT codes are licensed by the American Medical Association, so they are not used.

## Defects in the source data

The generator adds duplicate claims and claims with no member, so silver deduplication and quarantine have something to catch. The seed makes every run repeatable.

## Silver is overwritten, not merged

Each generator run replaces the whole source data set, so a MERGE would leave rows from earlier runs behind.

## Control and log tables sit in bronze

They live in the bronze schema of each catalog. A shared metadata workspace is not available on Free Edition.

## Dimensions keep their keys

Member, provider and status dimensions are upserted and never truncated. The date dimension is rebuilt because its keys come from the date.

## Member history is not tracked

The member dimension is type 1. The generator does not produce changes over time, so there is no history to keep.

## Gold is SQL

Bronze and silver are PySpark. Gold is SQL run on a warehouse, so analysts and reviewers can read the model without PySpark.
