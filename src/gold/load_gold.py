# Databricks notebook source
# Kimball star: claim line fact with date, member, provider and status.
from pyspark.sql import Window
from pyspark.sql import functions as F

dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")
silver = f"`{catalog}`.silver"
gold = f"`{catalog}`.gold"
UNKNOWN = -99

# COMMAND ----------


def upsert_dim(name, key, natural, source):
    """Existing members keep their key. Nothing is deleted."""
    table = f"{gold}.{name}"
    schema = f"{key} bigint, " + ", ".join(
        f"{c} {t}" for c, t in source.dtypes
    )
    spark.sql(f"CREATE TABLE IF NOT EXISTS {table} ({schema})")

    if spark.table(table).where(f"{key} = {UNKNOWN}").isEmpty():
        values = [UNKNOWN] + [
            "Unknown" if t == "string" else None for _, t in source.dtypes
        ]
        spark.createDataFrame([values], schema).write.mode(
            "append"
        ).saveAsTable(table)

    current = spark.table(table).where(f"{key} <> {UNKNOWN}")
    top = current.agg(F.max(key)).first()[0] or 0
    order = Window.orderBy(natural)
    added = source.join(current.select(natural), natural, "left_anti")
    added = added.withColumn(key, F.row_number().over(order) + top)
    known = source.join(current.select(natural, key), natural)
    known.unionByName(added).createOrReplaceTempView("dim_rows")

    same = " AND ".join(f"t.{c} <=> s.{c}" for c in source.columns)
    changes = ", ".join(
        f"t.{c} = s.{c}" for c in source.columns if c != natural
    )
    update = ""
    if changes:
        update = f"WHEN MATCHED AND NOT ({same}) THEN UPDATE SET {changes}"
    spark.sql(f"""
    MERGE INTO {table} AS t
    USING dim_rows AS s
    ON t.{natural} = s.{natural}
    {update}
    WHEN NOT MATCHED THEN INSERT *
    """)


# COMMAND ----------

claim = spark.table(f"{silver}.claim")
line = spark.table(f"{silver}.claim_line")

upsert_dim(
    "dim_member",
    "member_key",
    "member_id",
    spark.table(f"{silver}.member").select(
        "member_id", "birth_date", "payer_type"
    ),
)
upsert_dim(
    "dim_provider",
    "provider_key",
    "provider_id",
    spark.table(f"{silver}.provider").select("provider_id", "specialty"),
)
upsert_dim(
    "dim_claim_status",
    "claim_status_key",
    "claim_status",
    claim.select("claim_status").distinct(),
)

# COMMAND ----------

# Date keys are YYYYMMDD, so the table can be rebuilt safely
dates = spark.sql(f"""
SELECT
    CAST(date_format(d, 'yyyyMMdd') AS int) AS date_key,
    d AS full_date,
    year(d) AS year_number,
    month(d) AS month_number,
    date_format(d, 'MMMM') AS month_name,
    quarter(d) AS quarter_number
FROM (
    SELECT explode(sequence(DATE'2025-01-01', DATE'2026-12-31')) AS d
)
UNION ALL
SELECT {UNKNOWN}, NULL, NULL, NULL, 'Unknown', NULL
""")
dates.write.mode("overwrite").saveAsTable(f"{gold}.dim_date")

# COMMAND ----------


def date_key(column):
    key = F.date_format(column, "yyyyMMdd").cast("int")
    known = F.col(column).between("2025-01-01", "2026-12-31")
    return F.when(known, key).otherwise(F.lit(UNKNOWN))


def lookup(df, name, key, natural):
    dim = spark.table(f"{gold}.{name}").select(natural, key)
    return df.join(dim, natural, "left").fillna(UNKNOWN, [key])


fact = line.select(
    "claim_id", "line_number", "procedure_code",
    "billed_amount", "paid_amount",
).join(
    claim.select(
        "claim_id", "member_id", "provider_id", "claim_status",
        "service_date", "submitted_date",
    ),
    "claim_id",
    "left",
)
fact = lookup(fact, "dim_member", "member_key", "member_id")
fact = lookup(fact, "dim_provider", "provider_key", "provider_id")
fact = lookup(fact, "dim_claim_status", "claim_status_key", "claim_status")

# A Delta overwrite is atomic, so a failed load keeps the old rows
fact.select(
    date_key("service_date").alias("service_date_key"),
    date_key("submitted_date").alias("submitted_date_key"),
    "member_key",
    "provider_key",
    "claim_status_key",
    "claim_id",
    "line_number",
    "procedure_code",
    "billed_amount",
    "paid_amount",
    F.current_timestamp().alias("_gold_loaded_at"),
).write.mode("overwrite").saveAsTable(f"{gold}.fact_claim_line")
