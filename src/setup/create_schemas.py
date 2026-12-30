# Databricks notebook source
# Creates the catalog and one schema per layer. Safe to rerun.
dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")

# COMMAND ----------

spark.sql(f"CREATE CATALOG IF NOT EXISTS `{catalog}`")

# COMMAND ----------

for schema in ("bronze", "silver", "gold"):
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.{schema}")

# COMMAND ----------

# Volume that receives the source files
spark.sql(f"CREATE VOLUME IF NOT EXISTS `{catalog}`.bronze.landing")
