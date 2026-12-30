# Databricks notebook source
# Writes one CSV per entity to the landing volume. Reruns overwrite.
import csv

from claims_data import generate

dbutils.widgets.text("catalog", "claims_dev")
dbutils.widgets.text("seed", "42")
catalog = dbutils.widgets.get("catalog")
seed = int(dbutils.widgets.get("seed"))

# COMMAND ----------

folder = f"/Volumes/{catalog}/bronze/landing"

for name, rows in generate(seed=seed).items():
    with open(f"{folder}/{name}.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(name, len(rows))
