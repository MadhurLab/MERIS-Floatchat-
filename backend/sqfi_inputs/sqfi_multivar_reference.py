
import duckdb

DB = "data/argo/sqfi_temporal_test.duckdb"

con = duckdb.connect(DB, read_only=True)

query = """
SELECT
    COUNT(temperature) AS temperature_count,
    AVG(temperature) AS mean_temperature,
    COUNT(salinity) AS salinity_count,
    AVG(salinity) AS mean_salinity
FROM argo_measurements
"""

print("=== SQFI MULTI-VARIABLE REFERENCE ===")
print(con.execute(query).fetchdf().to_string(index=False))

con.close()
