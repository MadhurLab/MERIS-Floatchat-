
import duckdb

con = duckdb.connect(
    "data/argo/sqfi_temporal_test.duckdb",
    read_only=True
)

query = """
SELECT
    COUNT(*) AS row_count,
    COUNT(salinity) AS nonnull_count,
    AVG(salinity) AS mean_salinity,
    MIN(salinity) AS min_salinity,
    MAX(salinity) AS max_salinity
FROM argo_measurements
WHERE observation_time >=
      TIMESTAMPTZ '2024-01-01 00:00:00+00'
  AND observation_time <
      TIMESTAMPTZ '2025-01-01 00:00:00+00'
"""

print("=== 2024 REFERENCE RESULT ===")
print(con.execute(query).fetchdf().to_string(index=False))

con.close()
