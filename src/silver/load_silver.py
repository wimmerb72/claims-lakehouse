# Databricks notebook source
# Typed, deduplicated entities. Bad rows go to quarantine tables.
from pyspark.sql import Window
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")

MONEY = "decimal(12,2)"

# COMMAND ----------


def read(entity, keys):
    """One row per natural key."""
    df = spark.table(f"`{catalog}`.bronze.{entity}")
    order = Window.partitionBy(*keys).orderBy("_bronze_record_id")
    return (
        df.withColumn("_row", F.row_number().over(order))
        .where("_row = 1")
        .drop("_row")
    )


def split(df, checks):
    """Return good rows and bad rows with the first failed check."""
    reason = F.coalesce(
        *[
            F.when(~F.coalesce(test, F.lit(False)), F.lit(name))
            for name, test in checks
        ]
    )
    marked = df.withColumn("error_reason", reason)
    good = marked.where("error_reason IS NULL").drop("error_reason")
    return good, marked.where("error_reason IS NOT NULL")


def save(df, table):
    df.write.mode("overwrite").option("overwriteSchema", True).saveAsTable(
        f"`{catalog}`.silver.{table}"
    )


def publish(df, table, key_name, keys):
    """Add the surrogate key and audit columns, then overwrite."""
    business = [c for c in df.columns if not c.startswith("_")]
    key = F.sha2(F.concat_ws("|", *[F.col(k) for k in keys]), 256)
    record = F.to_json(F.struct(*business))
    out = df.select(
        key.alias(key_name),
        *business,
        F.lit("synthetic_claims").alias("_source_system"),
        "_bronze_record_id",
        F.lit(None).cast("timestamp").alias("_source_updated_at"),
        F.current_timestamp().alias("_silver_processed_at"),
        F.sha2(record, 256).alias("_record_hash"),
    )
    save(out, table)


# COMMAND ----------

members = read("members", ["member_id"]).withColumn(
    "birth_date", F.col("birth_date").try_cast("date")
)
good, bad = split(
    members,
    [
        ("missing_member_id", F.col("member_id").isNotNull()),
        ("invalid_birth_date", F.col("birth_date").isNotNull()),
    ],
)
publish(good, "member", "member_key", ["member_id"])
save(bad, "member_quarantine")

# COMMAND ----------

providers = read("providers", ["provider_id"])
good, bad = split(
    providers,
    [("missing_provider_id", F.col("provider_id").isNotNull())],
)
publish(good, "provider", "provider_key", ["provider_id"])
save(bad, "provider_quarantine")

# COMMAND ----------

statuses = ["paid", "denied", "pending"]
claims = (
    read("claims", ["claim_id"])
    .withColumn("service_date", F.col("service_date").try_cast("date"))
    .withColumn("submitted_date", F.col("submitted_date").try_cast("date"))
)
good, bad = split(
    claims,
    [
        ("missing_claim_id", F.col("claim_id").isNotNull()),
        ("missing_member_id", F.col("member_id").isNotNull()),
        ("missing_provider_id", F.col("provider_id").isNotNull()),
        ("invalid_service_date", F.col("service_date").isNotNull()),
        ("invalid_status", F.col("claim_status").isin(statuses)),
    ],
)
publish(good, "claim", "claim_key", ["claim_id"])
save(bad, "claim_quarantine")

# COMMAND ----------

keys = ["claim_id", "line_number"]
claim_ids = spark.table(f"`{catalog}`.silver.claim").select(
    "claim_id", F.lit(True).alias("has_claim")
)
lines = (
    read("claim_lines", keys)
    .withColumn("line_number", F.col("line_number").try_cast("int"))
    .withColumn("billed_amount", F.col("billed_amount").try_cast(MONEY))
    .withColumn("paid_amount", F.col("paid_amount").try_cast(MONEY))
    .join(claim_ids, "claim_id", "left")
)
good, bad = split(
    lines,
    [
        ("missing_line_number", F.col("line_number").isNotNull()),
        ("no_valid_claim", F.col("has_claim")),
        ("invalid_billed_amount", F.col("billed_amount") >= 0),
        ("invalid_paid_amount", F.col("paid_amount") >= 0),
    ],
)
publish(good.drop("has_claim"), "claim_line", "claim_line_key", keys)
save(bad.drop("has_claim"), "claim_line_quarantine")
