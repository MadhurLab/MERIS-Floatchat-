
import duckdb
import os

SOURCE_DB = "data/argo/meris.duckdb"
TEST_DB = "data/argo/sqfi_2017.duckdb"

if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

# Open the temporary target database
con = duckdb.connect(TEST_DB)

# Attach the original database as the schema "source"
con.execute(
    f"ATTACH '{SOURCE_DB}' AS source (READ_ONLY)"
)

# Create the filtered experimental dataset
con.execute("""
    CREATE TABLE argo_measurements AS
    SELECT *
    FROM source.argo_measurements
    WHERE observation_time >=
          TIMESTAMPTZ '2017-01-01 00:00:00+00'
      AND observation_time <
          TIMESTAMPTZ '2018-01-01 00:00:00+00'
      AND latitude BETWEEN 5 AND 25
      AND longitude BETWEEN 50 AND 75
      AND pressure BETWEEN 1000 AND 1500
""")

count = con.execute("""
    SELECT COUNT(*)
    FROM argo_measurements
""").fetchone()[0]

print("2017 test database created successfully.")
print("Rows:", count)
print("Database:", TEST_DB)

con.execute("DETACH source")
con.close()

