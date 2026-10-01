from pathlib import Path

import duckdb


# ============================================================
# MERIS DuckDB Builder
# ============================================================
#
# Converts the processed MERIS Parquet dataset into a
# DuckDB analytical database.
#
# Architecture:
#
#   ARGO NetCDF
#        ↓
#   Batch Parquet
#        ↓
#   DuckDB
#        ↓
#   argo_profiles
#   argo_measurements
#
# ============================================================


# ============================================================
# Project paths
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = (
    PROJECT_ROOT
    / "data"
    / "argo"
    / "processed"
)

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "argo"
    / "meris.duckdb"
)

PROFILES_DIR = (
    PROCESSED_DIR
    / "profiles"
)

MEASUREMENTS_DIR = (
    PROCESSED_DIR
    / "measurements"
)


# ============================================================
# Utility
# ============================================================

def normalize_path(path: Path) -> str:
    """
    Convert a Windows Path into a form suitable for DuckDB.

    Example:

        C:\\Users\\dell\\...
    
    becomes:

        C:/Users/dell/...
    """

    return path.as_posix()


def print_schema(
    connection,
    table_name: str,
):
    """Print a DuckDB table schema."""

    print()
    print(f"Schema: {table_name}")
    print("-" * 70)

    rows = connection.execute(
        f"DESCRIBE {table_name};"
    ).fetchall()

    for row in rows:

        column_name = row[0]
        column_type = row[1]

        print(
            f"  {column_name:35} {column_type}"
        )


# ============================================================
# Main
# ============================================================

def main():

    print("=" * 70)
    print("MERIS → DUCKDB DATABASE BUILDER")
    print("=" * 70)

    print(
        f"Project root:     {PROJECT_ROOT}"
    )

    print(
        f"Processed data:   {PROCESSED_DIR}"
    )

    print(
        f"Database:         {DATABASE_PATH}"
    )

    print("=" * 70)
    print()

    # --------------------------------------------------------
    # Verify directories
    # --------------------------------------------------------

    if not PROFILES_DIR.exists():

        raise FileNotFoundError(
            f"Profiles directory does not exist:\n"
            f"{PROFILES_DIR}"
        )

    if not MEASUREMENTS_DIR.exists():

        raise FileNotFoundError(
            f"Measurements directory does not exist:\n"
            f"{MEASUREMENTS_DIR}"
        )

    # --------------------------------------------------------
    # Find Parquet files
    # --------------------------------------------------------

    profile_files = sorted(
        PROFILES_DIR.glob("*.parquet")
    )

    measurement_files = sorted(
        MEASUREMENTS_DIR.glob("*.parquet")
    )

    print(
        f"Profile Parquet files:     "
        f"{len(profile_files):,}"
    )

    print(
        f"Measurement Parquet files: "
        f"{len(measurement_files):,}"
    )

    print()

    if not profile_files:

        raise FileNotFoundError(
            "No profile Parquet files found."
        )

    if not measurement_files:

        raise FileNotFoundError(
            "No measurement Parquet files found."
        )

    # --------------------------------------------------------
    # Database directory
    # --------------------------------------------------------

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Normalize paths
    # --------------------------------------------------------

    profile_glob = normalize_path(
        PROFILES_DIR / "*.parquet"
    )

    measurement_glob = normalize_path(
        MEASUREMENTS_DIR / "*.parquet"
    )

    print(
        f"Profile source:     {profile_glob}"
    )

    print(
        f"Measurement source: {measurement_glob}"
    )

    print()

    # --------------------------------------------------------
    # Connect to DuckDB
    # --------------------------------------------------------

    print("Opening DuckDB...")

    connection = duckdb.connect(
        str(DATABASE_PATH)
    )

    try:

        # ====================================================
        # PROFILE TABLE
        # ====================================================

        print()
        print("Creating argo_profiles...")

        connection.execute(
            """
            CREATE OR REPLACE TABLE argo_profiles AS
            SELECT *
            FROM read_parquet(?);
            """,
            [profile_glob],
        )

        print(
            "argo_profiles created successfully."
        )

        # ====================================================
        # MEASUREMENT TABLE
        # ====================================================

        print()
        print(
            "Creating argo_measurements..."
        )

        connection.execute(
            """
            CREATE OR REPLACE TABLE argo_measurements AS
            SELECT *
            FROM read_parquet(?);
            """,
            [measurement_glob],
        )

        print(
            "argo_measurements created successfully."
        )

        # ====================================================
        # COUNTS
        # ====================================================

        print()
        print("=" * 70)
        print("DUCKDB DATABASE SUMMARY")
        print("=" * 70)

        profile_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM argo_profiles;
            """
        ).fetchone()[0]

        measurement_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM argo_measurements;
            """
        ).fetchone()[0]

        print(
            f"Profiles:       {profile_count:,}"
        )

        print(
            f"Measurements:   {measurement_count:,}"
        )

        # ====================================================
        # SCHEMAS
        # ====================================================

        print_schema(
            connection,
            "argo_profiles",
        )

        print_schema(
            connection,
            "argo_measurements",
        )

        # ====================================================
        # PROFILE SAMPLE
        # ====================================================

        print()
        print("Sample profiles")
        print("-" * 70)

        profile_rows = connection.execute(
            """
            SELECT
                profile_id,
                platform_number,
                cycle_number,
                observation_time,
                latitude,
                longitude,
                data_mode
            FROM argo_profiles
            ORDER BY profile_id
            LIMIT 5;
            """
        ).fetchall()

        for row in profile_rows:

            print(row)

        # ====================================================
        # MEASUREMENT SAMPLE
        # ====================================================

        print()
        print("Sample measurements")
        print("-" * 70)

        measurement_rows = connection.execute(
            """
            SELECT
                measurement_id,
                profile_id,
                platform_number,
                cycle_number,
                pressure,
                temperature,
                salinity,
                pressure_qc,
                temperature_qc,
                salinity_qc
            FROM argo_measurements
            ORDER BY measurement_id
            LIMIT 10;
            """
        ).fetchall()

        for row in measurement_rows:

            print(row)

        # ====================================================
        # DATA QUALITY CHECK
        # ====================================================

        print()
        print("Data quality check")
        print("-" * 70)

        quality = connection.execute(
            """
            SELECT

                COUNT(*) AS total_rows,

                COUNT(pressure)
                    AS pressure_present,

                COUNT(temperature)
                    AS temperature_present,

                COUNT(salinity)
                    AS salinity_present,

                COUNT(pressure_qc)
                    AS pressure_qc_present,

                COUNT(temperature_qc)
                    AS temperature_qc_present,

                COUNT(salinity_qc)
                    AS salinity_qc_present

            FROM argo_measurements;
            """
        ).fetchone()

        print(
            f"Total measurements:      {quality[0]:,}"
        )

        print(
            f"Pressure present:        {quality[1]:,}"
        )

        print(
            f"Temperature present:     {quality[2]:,}"
        )

        print(
            f"Salinity present:        {quality[3]:,}"
        )

        print(
            f"Pressure QC present:     {quality[4]:,}"
        )

        print(
            f"Temperature QC present:  {quality[5]:,}"
        )

        print(
            f"Salinity QC present:     {quality[6]:,}"
        )

        # ====================================================
        # SCIENTIFIC SANITY CHECK
        # ====================================================

        print()
        print("Scientific sanity check")
        print("-" * 70)

        stats = connection.execute(
            """
            SELECT

                COUNT(*) AS observations,

                AVG(temperature)
                    AS avg_temperature,

                MIN(temperature)
                    AS min_temperature,

                MAX(temperature)
                    AS max_temperature,

                AVG(salinity)
                    AS avg_salinity,

                MIN(salinity)
                    AS min_salinity,

                MAX(salinity)
                    AS max_salinity

            FROM argo_measurements

            WHERE temperature IS NOT NULL
              AND salinity IS NOT NULL;
            """
        ).fetchone()

        print(
            f"Observations:       {stats[0]:,}"
        )

        print(
            f"Avg temperature:    {stats[1]}"
        )

        print(
            f"Min temperature:    {stats[2]}"
        )

        print(
            f"Max temperature:    {stats[3]}"
        )

        print(
            f"Avg salinity:       {stats[4]}"
        )

        print(
            f"Min salinity:       {stats[5]}"
        )

        print(
            f"Max salinity:       {stats[6]}"
        )

        # ====================================================
        # DATABASE SIZE
        # ====================================================

        print()
        print("Database information")
        print("-" * 70)

        database_size = DATABASE_PATH.stat().st_size

        database_size_mb = (
            database_size
            / (1024 * 1024)
        )

        print(
            f"Database size:      "
            f"{database_size_mb:.2f} MB"
        )

        # ====================================================
        # COMPLETE
        # ====================================================

        print()
        print("=" * 70)
        print("DUCKDB BUILD COMPLETE")
        print("=" * 70)

        print(
            f"Database: {DATABASE_PATH}"
        )

        print()
        print(
            "Tables created:"
        )

        print(
            "  ✓ argo_profiles"
        )

        print(
            "  ✓ argo_measurements"
        )

        print("=" * 70)

    finally:

        connection.close()


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    main()