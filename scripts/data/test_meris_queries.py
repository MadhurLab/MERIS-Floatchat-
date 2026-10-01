from pathlib import Path

import duckdb


# ============================================================
# MERIS Scientific Query Test Suite
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "argo"
    / "meris.duckdb"
)


def run_query(
    connection,
    title,
    sql,
):
    print()
    print("=" * 70)
    print(title)
    print("=" * 70)

    print(sql.strip())
    print()

    result = connection.execute(sql).fetchall()

    for row in result:
        print(row)

    print(
        f"\nRows returned: {len(result):,}"
    )


def main():

    print("=" * 70)
    print("MERIS SCIENTIFIC QUERY TESTS")
    print("=" * 70)

    print(
        f"Database: {DATABASE_PATH}"
    )

    connection = duckdb.connect(
        str(DATABASE_PATH),
        read_only=True,
    )

    try:

        # ====================================================
        # Query 1 — Dataset overview
        # ====================================================

        run_query(
            connection,
            "QUERY 1 — DATASET OVERVIEW",
            """
            SELECT
                COUNT(*) AS measurements,
                COUNT(DISTINCT profile_id)
                    AS profiles,
                COUNT(DISTINCT platform_number)
                    AS platforms
            FROM argo_measurements;
            """,
        )

        # ====================================================
        # Query 2 — QC-filtered temperature statistics
        # ====================================================

        run_query(
            connection,
            "QUERY 2 — QC-FILTERED TEMPERATURE",
            """
            SELECT
                COUNT(*) AS observations,
                AVG(temperature)
                    AS average_temperature,
                MIN(temperature)
                    AS minimum_temperature,
                MAX(temperature)
                    AS maximum_temperature
            FROM argo_measurements
            WHERE temperature IS NOT NULL
              AND temperature_qc = '1';
            """,
        )

        # ====================================================
        # Query 3 — Arabian Sea / Northern Indian Ocean
        # ====================================================

        run_query(
            connection,
            "QUERY 3 — SPATIAL FILTER",
            """
            SELECT
                COUNT(*) AS observations
            FROM argo_measurements
            WHERE latitude BETWEEN 5 AND 25
              AND longitude BETWEEN 50 AND 80;
            """,
        )

        # ====================================================
        # Query 4 — Depth/pressure range
        #
        # Important:
        # PRES is pressure in decibar.
        # We deliberately call it pressure here rather
        # than silently treating it as geometric depth.
        # ====================================================

        run_query(
            connection,
            "QUERY 4 — PRESSURE RANGE",
            """
            SELECT
                COUNT(*) AS observations,
                AVG(temperature)
                    AS average_temperature,
                AVG(salinity)
                    AS average_salinity
            FROM argo_measurements
            WHERE pressure BETWEEN 500 AND 1000
              AND temperature IS NOT NULL
              AND salinity IS NOT NULL
              AND temperature_qc = '1'
              AND salinity_qc = '1';
            """,
        )

        # ====================================================
        # Query 5 — Platform profile
        # ====================================================

        run_query(
            connection,
            "QUERY 5 — PLATFORM PROFILE",
            """
            SELECT
                platform_number,
                cycle_number,
                observation_time,
                latitude,
                longitude
            FROM argo_profiles
            WHERE platform_number = '1901517'
            ORDER BY cycle_number
            LIMIT 10;
            """,
        )

        # ====================================================
        # Query 6 — Temperature by pressure range
        # ====================================================

        run_query(
            connection,
            "QUERY 6 — TEMPERATURE BY PRESSURE BAND",
            """
            SELECT
                CASE
                    WHEN pressure < 100
                        THEN '0-100 dbar'

                    WHEN pressure < 500
                        THEN '100-500 dbar'

                    WHEN pressure < 1000
                        THEN '500-1000 dbar'

                    ELSE '1000+ dbar'
                END AS pressure_band,

                COUNT(*) AS observations,

                AVG(temperature)
                    AS average_temperature

            FROM argo_measurements

            WHERE temperature IS NOT NULL
              AND temperature_qc = '1'

            GROUP BY pressure_band

            ORDER BY pressure_band;
            """,
        )

        # ====================================================
        # Query 7 — Provenance
        # ====================================================

        run_query(
    connection,
    "QUERY 7 — SOURCE PROVENANCE",
    """
    SELECT
        m.data_mode,
        p.data_centre,
        m.dataset_version,
        COUNT(*) AS observations
    FROM argo_measurements AS m
    JOIN argo_profiles AS p
        ON m.profile_id = p.profile_id
    GROUP BY
        m.data_mode,
        p.data_centre,
        m.dataset_version
    ORDER BY observations DESC;
    """,
    )
        
    finally:

        connection.close()

    print()
    print("=" * 70)
    print("MERIS QUERY TESTS COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()