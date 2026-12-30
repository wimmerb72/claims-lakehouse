# Databricks notebook source
# Full copy of each active source file, all columns as strings.
from datetime import datetime, timezone

from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "claims_dev")
dbutils.widgets.text("environment", "dev")
catalog = dbutils.widgets.get("catalog")
environment = dbutils.widgets.get("environment")
bronze = f"`{catalog}`.bronze"

# COMMAND ----------

# Dev loads every active row; prod loads released rows only
control = spark.table(f"{bronze}.load_control").where("is_active")
if environment == "prod":
    control = control.where("environment = 'prod'")
entities = control.collect()
if not entities:
    raise ValueError(f"No active control rows for {environment}")

# COMMAND ----------


def load(entity, file_name):
    path = f"/Volumes/{catalog}/bronze/landing/{file_name}"
    df = spark.read.option("header", True).csv(path)
    record = F.to_json(F.struct(*df.columns))
    out = df.select(
        "*",
        F.sha2(record, 256).alias("_bronze_record_id"),
        F.lit(file_name).alias("_source_file"),
        F.current_timestamp().alias("_ingested_at"),
    )
    target = f"{bronze}.{entity}"
    out.write.mode("overwrite").option(
        "overwriteSchema", True
    ).saveAsTable(target)
    return spark.table(target).count()


def log(entity, status, row_count, error):
    row = (entity, status, row_count, error, datetime.now(timezone.utc))
    columns = (
        "entity string, status string, row_count long, "
        "error string, logged_at timestamp"
    )
    spark.createDataFrame([row], columns).write.mode("append").saveAsTable(
        f"{bronze}.load_log"
    )


# COMMAND ----------

failed = []
for item in entities:
    try:
        count = load(item.entity, item.file_name)
        log(item.entity, "succeeded", count, None)
    except Exception as error:
        log(item.entity, "failed", None, str(error)[:500])
        failed.append(item.entity)

if failed:
    raise RuntimeError(f"Bronze load failed: {', '.join(failed)}")
