from pathlib import Path
import os

import duckdb
from fastapi import APIRouter, HTTPException


router = APIRouter()


# MERIS project root:
# MERIS/backend/api/src/routes/floats.py
PROJECT_ROOT = Path(__file__).resolve().parents[4]

DATABASE_PATH = Path(
    os.getenv(
        "MERIS_DB_PATH",
        str(PROJECT_ROOT / "data" / "argo" / "meris.duckdb"),
    )
)


@router.get("/floats")
def get_floats():
    """
    Return ARGO profile locations for the interactive map.

    This endpoint reads profile-level data from DuckDB.
    It intentionally does not return measurement-level rows,
    keeping the map payload relatively small.
    """

    if not DATABASE_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail={
                "error": "MERIS DuckDB database was not found.",
                "database_path": str(DATABASE_PATH),
            },
        )

    connection = None

    try:
        connection = duckdb.connect(
            str(DATABASE_PATH),
            read_only=True,
        )

        rows = connection.execute(
            """
            SELECT
                profile_id,
                platform_number,
                cycle_number,
                observation_time,
                latitude,
                longitude,
                position_qc,
                data_mode
            FROM argo_profiles
            WHERE latitude IS NOT NULL
              AND longitude IS NOT NULL
            ORDER BY observation_time DESC
            """
        ).fetchall()

        columns = [
            "profile_id",
            "platform_number",
            "cycle_number",
            "observation_time",
            "latitude",
            "longitude",
            "position_qc",
            "data_mode",
        ]

        floats = [
            dict(zip(columns, row))
            for row in rows
        ]

        return {
            "count": len(floats),
            "floats": floats,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Failed to read ARGO profiles.",
                "details": str(error),
            },
        )

    finally:
        if connection is not None:
            connection.close()