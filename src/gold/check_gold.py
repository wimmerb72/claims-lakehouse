# Databricks notebook source
# Fails the job when gold does not reconcile to silver.
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")

fact = spark.table(f"`{catalog}`.gold.fact_claim_line")
line = spark.table(f"`{catalog}`.silver.claim_line")

# COMMAND ----------


def totals(df):
    return df.agg(
        F.count("*"), F.sum("billed_amount"), F.sum("paid_amount")
    ).first()


problems = []
if totals(fact) != totals(line):
    problems.append("fact rows or amounts differ from silver")

# COMMAND ----------

# Fact column, dimension table, dimension key
RELATIONS = [
    ("service_date_key", "dim_date", "date_key"),
    ("submitted_date_key", "dim_date", "date_key"),
    ("member_key", "dim_member", "member_key"),
    ("provider_key", "dim_provider", "provider_key"),
    ("claim_status_key", "dim_claim_status", "claim_status_key"),
]
for column, name, key in RELATIONS:
    dim = spark.table(f"`{catalog}`.gold.{name}")
    if dim.count() != dim.select(key).distinct().count():
        problems.append(f"{name}: duplicate keys")
    keys = dim.select(F.col(key).alias(column))
    orphans = fact.join(keys, column, "left_anti").count()
    if orphans:
        problems.append(f"{column}: {orphans} rows with no dimension row")

if problems:
    raise AssertionError("; ".join(problems))
