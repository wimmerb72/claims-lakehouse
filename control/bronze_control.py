# Databricks notebook source
# Every bronze control row lives here. Edit this file, not the table.
# Release: set environment to "prod". Retire: set is_active to False.
dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")
table = f"`{catalog}`.bronze.load_control"

# COMMAND ----------

# entity, file_name, environment, is_active
rows = [
    ("members", "members.csv", "dev", True),
    ("providers", "providers.csv", "dev", True),
    ("claims", "claims.csv", "dev", True),
    ("claim_lines", "claim_lines.csv", "dev", True),
]
columns = (
    "entity string, file_name string, "
    "environment string, is_active boolean"
)
spark.createDataFrame(rows, columns).createOrReplaceTempView("control_rows")

# COMMAND ----------

spark.sql(f"CREATE TABLE IF NOT EXISTS {table} ({columns})")

# Insert new rows and update changed ones. Never delete.
spark.sql(f"""
MERGE INTO {table} AS t
USING control_rows AS s
ON t.entity = s.entity
WHEN MATCHED AND NOT (
    t.file_name <=> s.file_name
    AND t.environment <=> s.environment
    AND t.is_active <=> s.is_active
) THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
""")

# COMMAND ----------

# Rows in the table but not in this file
extra = spark.sql(f"""
SELECT entity FROM {table}
EXCEPT
SELECT entity FROM control_rows
""")
display(extra)
