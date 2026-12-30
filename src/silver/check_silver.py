# Databricks notebook source
# Fails the job when silver does not reconcile to bronze.
dbutils.widgets.text("catalog", "claims_dev")
catalog = dbutils.widgets.get("catalog")

ENTITIES = {
    "members": ("member", ["member_id"]),
    "providers": ("provider", ["provider_id"]),
    "claims": ("claim", ["claim_id"]),
    "claim_lines": ("claim_line", ["claim_id", "line_number"]),
}

# COMMAND ----------

problems = []
for source, (target, keys) in ENTITIES.items():
    bronze = spark.table(f"`{catalog}`.bronze.{source}")
    silver = spark.table(f"`{catalog}`.silver.{target}")
    bad = spark.table(f"`{catalog}`.silver.{target}_quarantine")
    expected = bronze.select(*keys).distinct().count()
    good_count, bad_count = silver.count(), bad.count()
    print(target, expected, good_count, bad_count)
    if good_count + bad_count != expected:
        problems.append(f"{target}: rows do not reconcile")
    if silver.select(*keys).distinct().count() != good_count:
        problems.append(f"{target}: duplicate keys")

if problems:
    raise AssertionError("; ".join(problems))
