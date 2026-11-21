
import duckdb

con = duckdb.connect(
    "data/argo/meris.duckdb",
    read_only=True
)

query = """
SELECT
    salinity_adjusted_qc,
    COUNT(*) AS row_count,
    COUNT(salinity_adjusted) AS nonnull_adjusted_salinity,
    MIN(salinity_adjusted) AS min_salinity,
    MAX(salinity_adjusted) AS max_salinity
FROM argo_measurements
WHERE observation_time >= TIMESTAMPTZ '2017-01-01 00:00:00+00'
  AND observation_time < TIMESTAMPTZ '2018-01-01 00:00:00+00'
  AND latitude BETWEEN 5 AND 25
  AND longitude BETWEEN 50 AND 75
  AND pressure BETWEEN 1000 AND 1500
GROUP BY salinity_adjusted_qc
ORDER BY salinity_adjusted_qc
"""

print("=== 2017 QC distribution in candidate slice ===")
print(con.execute(query).fetchdf().to_string(index=False))

print("\n=== Reference query: QC flag 1 only ===")
print(con.execute("""
    SELECT COUNT(*) AS row_count,
           COUNT(salinity_adjusted) AS nonnull_adjusted_salinity
    FROM argo_measurements
    WHERE observation_time >= TIMESTAMPTZ '2017-01-01 00:00:00+00'
      AND observation_time < TIMESTAMPTZ '2018-01-01 00:00:00+00'
      AND latitude BETWEEN 5 AND 25
      AND longitude BETWEEN 50 AND 75
      AND pressure BETWEEN 1000 AND 1500
      AND salinity_adjusted_qc = '1'
""").fetchdf().to_string(index=False))

con.close()

