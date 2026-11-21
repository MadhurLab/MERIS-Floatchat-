
import duckdb

con = duckdb.connect(
    "data/argo/meris.duckdb",
    read_only=True
)

print("=== ARGO MEASUREMENTS SCHEMA ===")
print(
    con.execute(
        "DESCRIBE SELECT * FROM argo_measurements"
    ).fetchdf().to_string(index=False)
)

print("\n=== SALINITY-RELATED COLUMNS ===")
columns = con.execute(
    "DESCRIBE SELECT * FROM argo_measurements"
).fetchdf()

for name in columns["column_name"]:
    if "salinity" in name.lower():
        print(name)

con.close()
