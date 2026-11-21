
import duckdb
import os

SOURCE_DB = "data/argo/meris.duckdb"
TEST_DB = "data/argo/sqfi_temporal_test.duckdb"

if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

con = duckdb.connect(TEST_DB)

con.execute(
    f"ATTACH '{SOURCE_DB}' AS source (READ_ONLY)"
)

# Deliberately retain ALL years.
# Apply only the spatial and pressure constraints.
con.execute("""
    CREATE TABLE argo_measurements AS
    SELECT *
    FROM source.argo_measurements
    WHERE latitude BETWEEN 5 AND 25
      AND longitude BETWEEN 50 AND 75
      AND pressure BETWEEN 1000 AND 1500
""")

summary = con.execute("""
    SELECT
        COUNT(*) AS total_rows,
        MIN(observation_time) AS earliest_observation,
        MAX(observation_time) AS latest_observation
    FROM argo_measurements
""").fetchdf()

print("Temporal test database created.")
print(summary.to_string(index=False))

con.execute("DETACH source")
con.close()
