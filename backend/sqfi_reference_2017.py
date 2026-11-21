
import duckdb

DB_PATH = "data/argo/meris.duckdb"

con = duckdb.connect(DB_PATH, read_only=True)

conditions = """
    observation_time >= TIMESTAMPTZ '2017-01-01 00:00:00+00'
    AND observation_time < TIMESTAMPTZ '2018-01-01 00:00:00+00'
    AND latitude BETWEEN 5 AND 25
    AND longitude BETWEEN 50 AND 75
    AND pressure BETWEEN 1000 AND 1500
"""

experiments = [
    {
        "name": "E1_RAW_GOOD",
        "measurement": "salinity",
        "qc_column": "salinity_qc",
        "good_only": True
    },
    {
        "name": "E2_RAW_ALL",
        "measurement": "salinity",
        "qc_column": "salinity_qc",
        "good_only": False
    },
    {
        "name": "E3_ADJUSTED_GOOD",
        "measurement": "salinity_adjusted",
        "qc_column": "salinity_adjusted_qc",
        "good_only": True
    },
    {
        "name": "E4_ADJUSTED_ALL",
        "measurement": "salinity_adjusted",
        "qc_column": "salinity_adjusted_qc",
        "good_only": False
    }
]

for exp in experiments:
    measurement = exp["measurement"]
    qc_column = exp["qc_column"]

    qc_filter = (
        f"AND {qc_column} = '1'"
        if exp["good_only"]
        else ""
    )

    sql = f"""
        SELECT
            COUNT(*) AS row_count,
            COUNT({measurement}) AS nonnull_count,
            AVG({measurement}) AS mean_salinity,
            MIN({measurement}) AS min_salinity,
            MAX({measurement}) AS max_salinity
        FROM argo_measurements
        WHERE {conditions}
        {qc_filter}
    """

    print("\n" + "=" * 65)
    print(exp["name"])
    print("=" * 65)
    print("SQL:")
    print(sql)

    result = con.execute(sql).fetchdf()
    print("\nRESULT:")
    print(result.to_string(index=False))

con.close()