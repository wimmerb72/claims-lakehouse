# Design decisions

## Environments are split by catalog

Dev and prod use the catalogs `claims_dev` and `claims_prod` in one workspace. Separate workspaces would be preferred, but Databricks Free Edition provides one.

## Synthetic data only

All data is generated, so the repo can be public and anyone can run it.

## Generic claims model

Table and column names are generic claims concepts, not taken from any vendor or client system.

## Serverless compute

Jobs run on serverless, which is what Free Edition provides.
