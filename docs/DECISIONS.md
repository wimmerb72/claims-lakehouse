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
