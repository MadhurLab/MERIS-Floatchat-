from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from netCDF4 import Dataset, chartostring


# ============================================================
# MERIS ARGO → PARQUET INGESTION
#
# Design:
#   NetCDF → batches → Parquet
#
# This version:
#   - processes files in batches
#   - does not keep the entire dataset in RAM
#   - supports N_PROF > 1
#   - handles masked NetCDF values
#   - preserves QC values
#   - preserves adjusted measurements
#   - records failed files
#   - supports test runs
# ============================================================


DEFAULT_INPUT = Path("data/argo/extracted")
DEFAULT_OUTPUT = Path("data/argo/processed")
DEFAULT_METADATA = Path("data/argo/metadata")

NETCDF_EPOCH = datetime(1950, 1, 1, tzinfo=timezone.utc)


# ============================================================
# NetCDF helpers
# ============================================================

def decode_value(value: Any) -> Any:
    """Convert NumPy / NetCDF values into normal Python values."""

    if value is None:
        return None

    if np.ma.isMaskedArray(value):
        if np.ma.is_masked(value):
            return None

        value = value.filled()

    if isinstance(value, np.ndarray):
        if value.size == 0:
            return None

        if value.ndim == 0:
            value = value.item()

    if isinstance(value, bytes):
        return value.decode("utf-8", errors="ignore").strip()

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            return None

    return value


def decode_string(value: Any) -> str | None:
    """Decode ARGO character/string variables."""

    if value is None:
        return None

    try:

        if np.ma.isMaskedArray(value):

            if np.all(value.mask):
                return None

            value = value.filled(b"")

        if isinstance(value, np.ndarray):

            if value.dtype.kind in ("S", "U"):

                try:
                    value = chartostring(value)

                    if isinstance(value, np.ndarray):
                        value = value.flat[0]

                except Exception:

                    value = "".join(
                        x.decode("utf-8", errors="ignore")
                        if isinstance(x, bytes)
                        else str(x)
                        for x in value.flat
                    )

        if isinstance(value, bytes):
            return value.decode(
                "utf-8",
                errors="ignore",
            ).strip()

        return str(value).strip()

    except Exception:
        return None


def get_profile_scalar(
    ds: Dataset,
    variable_name: str,
    profile_index: int,
):
    """Read a profile-level scalar."""

    if variable_name not in ds.variables:
        return None

    try:

        value = ds.variables[variable_name][profile_index]

        if np.ma.is_masked(value):
            return None

        return decode_value(value)

    except Exception:
        return None


def get_profile_string(
    ds: Dataset,
    variable_name: str,
    profile_index: int,
) -> str | None:
    """Read a profile-level string."""

    if variable_name not in ds.variables:
        return None

    try:

        value = ds.variables[variable_name][profile_index]

        return decode_string(value)

    except Exception:
        return None


def clean_number(value: Any):
    """Convert numeric values to float or None."""

    if value is None:
        return None

    try:

        value = float(value)

        if math.isnan(value) or math.isinf(value):
            return None

        return value

    except (TypeError, ValueError):
        return None


def get_level_value(
    ds: Dataset,
    variable_name: str,
    profile_index: int,
    level_index: int,
):
    """Read one measurement-level numeric value."""

    if variable_name not in ds.variables:
        return None

    try:

        value = ds.variables[variable_name][
            profile_index,
            level_index,
        ]

        if np.ma.is_masked(value):
            return None

        return clean_number(value)

    except Exception:
        return None


def get_level_qc(
    ds: Dataset,
    variable_name: str,
    profile_index: int,
    level_index: int,
):
    """Read one measurement-level QC value."""

    if variable_name not in ds.variables:
        return None

    try:

        value = ds.variables[variable_name][
            profile_index,
            level_index,
        ]

        if np.ma.is_masked(value):
            return None

        return decode_string(value)

    except Exception:
        return None


def juld_to_datetime(juld: Any):
    """Convert ARGO JULD into UTC datetime."""

    if juld is None:
        return None

    try:

        return NETCDF_EPOCH + timedelta(
            days=float(juld)
        )

    except (
        TypeError,
        ValueError,
        OverflowError,
    ):
        return None


# ============================================================
# Single NetCDF file
# ============================================================

def process_file(
    nc_path: Path,
    profile_rows: list[dict],
    measurement_rows: list[dict],
    errors: list[dict],
    dataset_version: str,
    profile_id_start: int,
    measurement_id_start: int,
):
    """
    Process one NetCDF file.

    Returns:
        next_profile_id
        next_measurement_id
    """

    profile_id = profile_id_start
    measurement_id = measurement_id_start

    try:

        with Dataset(nc_path, "r") as ds:

            if "N_PROF" not in ds.dimensions:
                raise ValueError(
                    "Missing N_PROF dimension"
                )

            if "N_LEVELS" not in ds.dimensions:
                raise ValueError(
                    "Missing N_LEVELS dimension"
                )

            n_prof = len(
                ds.dimensions["N_PROF"]
            )

            n_levels = len(
                ds.dimensions["N_LEVELS"]
            )

            for profile_index in range(n_prof):

                platform_number = get_profile_string(
                    ds,
                    "PLATFORM_NUMBER",
                    profile_index,
                )

                cycle_number = get_profile_scalar(
                    ds,
                    "CYCLE_NUMBER",
                    profile_index,
                )

                latitude = clean_number(
                    get_profile_scalar(
                        ds,
                        "LATITUDE",
                        profile_index,
                    )
                )

                longitude = clean_number(
                    get_profile_scalar(
                        ds,
                        "LONGITUDE",
                        profile_index,
                    )
                )

                juld = get_profile_scalar(
                    ds,
                    "JULD",
                    profile_index,
                )

                observation_time = juld_to_datetime(
                    juld
                )

                current_profile_id = profile_id

                # ------------------------------------------------
                # Profile
                # ------------------------------------------------

                profile_rows.append(
                    {
                        "profile_id": current_profile_id,

                        "platform_number":
                            platform_number,

                        "cycle_number":
                            cycle_number,

                        "direction":
                            get_profile_string(
                                ds,
                                "DIRECTION",
                                profile_index,
                            ),

                        "observation_time":
                            observation_time,

                        "latitude":
                            latitude,

                        "longitude":
                            longitude,

                        "position_qc":
                            get_profile_string(
                                ds,
                                "POSITION_QC",
                                profile_index,
                            ),

                        "juld_qc":
                            get_profile_string(
                                ds,
                                "JULD_QC",
                                profile_index,
                            ),

                        "data_centre":
                            get_profile_string(
                                ds,
                                "DATA_CENTRE",
                                profile_index,
                            ),

                        "dc_reference":
                            get_profile_string(
                                ds,
                                "DC_REFERENCE",
                                profile_index,
                            ),

                        "data_mode":
                            get_profile_string(
                                ds,
                                "DATA_MODE",
                                profile_index,
                            ),

                        "project_name":
                            get_profile_string(
                                ds,
                                "PROJECT_NAME",
                                profile_index,
                            ),

                        "pi_name":
                            get_profile_string(
                                ds,
                                "PI_NAME",
                                profile_index,
                            ),

                        "platform_type":
                            get_profile_string(
                                ds,
                                "PLATFORM_TYPE",
                                profile_index,
                            ),

                        "wmo_inst_type":
                            get_profile_string(
                                ds,
                                "WMO_INST_TYPE",
                                profile_index,
                            ),

                        "float_serial_number":
                            get_profile_string(
                                ds,
                                "FLOAT_SERIAL_NO",
                                profile_index,
                            ),

                        "firmware_version":
                            get_profile_string(
                                ds,
                                "FIRMWARE_VERSION",
                                profile_index,
                            ),

                        "vertical_sampling_scheme":
                            get_profile_string(
                                ds,
                                "VERTICAL_SAMPLING_SCHEME",
                                profile_index,
                            ),

                        "profile_pres_qc":
                            get_profile_string(
                                ds,
                                "PROFILE_PRES_QC",
                                profile_index,
                            ),

                        "profile_temp_qc":
                            get_profile_string(
                                ds,
                                "PROFILE_TEMP_QC",
                                profile_index,
                            ),

                        "profile_psal_qc":
                            get_profile_string(
                                ds,
                                "PROFILE_PSAL_QC",
                                profile_index,
                            ),

                        "config_mission_number":
                            get_profile_scalar(
                                ds,
                                "CONFIG_MISSION_NUMBER",
                                profile_index,
                            ),

                        "source_file":
                            str(nc_path),

                        "dataset_version":
                            dataset_version,
                    }
                )

                # ------------------------------------------------
                # Measurements
                # ------------------------------------------------

                for level_index in range(n_levels):

                    pressure = get_level_value(
                        ds,
                        "PRES",
                        profile_index,
                        level_index,
                    )

                    temperature = get_level_value(
                        ds,
                        "TEMP",
                        profile_index,
                        level_index,
                    )

                    salinity = get_level_value(
                        ds,
                        "PSAL",
                        profile_index,
                        level_index,
                    )

                    # Ignore completely empty levels.
                    if (
                        pressure is None
                        and temperature is None
                        and salinity is None
                    ):
                        continue

                    measurement_rows.append(
                        {
                            "measurement_id":
                                measurement_id,

                            "profile_id":
                                current_profile_id,

                            "platform_number":
                                platform_number,

                            "cycle_number":
                                cycle_number,

                            "observation_time":
                                observation_time,

                            "latitude":
                                latitude,

                            "longitude":
                                longitude,

                            "pressure":
                                pressure,

                            "temperature":
                                temperature,

                            "salinity":
                                salinity,

                            "pressure_qc":
                                get_level_qc(
                                    ds,
                                    "PRES_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "temperature_qc":
                                get_level_qc(
                                    ds,
                                    "TEMP_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "salinity_qc":
                                get_level_qc(
                                    ds,
                                    "PSAL_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "pressure_adjusted":
                                get_level_value(
                                    ds,
                                    "PRES_ADJUSTED",
                                    profile_index,
                                    level_index,
                                ),

                            "temperature_adjusted":
                                get_level_value(
                                    ds,
                                    "TEMP_ADJUSTED",
                                    profile_index,
                                    level_index,
                                ),

                            "salinity_adjusted":
                                get_level_value(
                                    ds,
                                    "PSAL_ADJUSTED",
                                    profile_index,
                                    level_index,
                                ),

                            "pressure_adjusted_qc":
                                get_level_qc(
                                    ds,
                                    "PRES_ADJUSTED_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "temperature_adjusted_qc":
                                get_level_qc(
                                    ds,
                                    "TEMP_ADJUSTED_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "salinity_adjusted_qc":
                                get_level_qc(
                                    ds,
                                    "PSAL_ADJUSTED_QC",
                                    profile_index,
                                    level_index,
                                ),

                            "pressure_adjusted_error":
                                get_level_value(
                                    ds,
                                    "PRES_ADJUSTED_ERROR",
                                    profile_index,
                                    level_index,
                                ),

                            "temperature_adjusted_error":
                                get_level_value(
                                    ds,
                                    "TEMP_ADJUSTED_ERROR",
                                    profile_index,
                                    level_index,
                                ),

                            "salinity_adjusted_error":
                                get_level_value(
                                    ds,
                                    "PSAL_ADJUSTED_ERROR",
                                    profile_index,
                                    level_index,
                                ),

                            "data_mode":
                                get_profile_string(
                                    ds,
                                    "DATA_MODE",
                                    profile_index,
                                ),

                            "source_file":
                                str(nc_path),

                            "dataset_version":
                                dataset_version,
                        }
                    )

                    measurement_id += 1

                profile_id += 1

    except Exception as exc:

        errors.append(
            {
                "file": str(nc_path),
                "error": repr(exc),
            }
        )

    return profile_id, measurement_id


# ============================================================
# Write a batch
# ============================================================

def write_batch(
    profile_rows: list[dict],
    measurement_rows: list[dict],
    profiles_dir: Path,
    measurements_dir: Path,
    batch_number: int,
):
    """Write one ingestion batch to Parquet."""

    if profile_rows:

        profiles_df = pd.DataFrame(
            profile_rows
        )

        profile_path = (
            profiles_dir
            / f"part-{batch_number:05d}.parquet"
        )

        profiles_df.to_parquet(
            profile_path,
            engine="pyarrow",
            index=False,
        )

    if measurement_rows:

        measurements_df = pd.DataFrame(
            measurement_rows
        )

        measurement_path = (
            measurements_dir
            / f"part-{batch_number:05d}.parquet"
        )

        measurements_df.to_parquet(
            measurement_path,
            engine="pyarrow",
            index=False,
        )


# ============================================================
# Main
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Batch-convert ARGO NetCDF "
            "profiles into MERIS Parquet."
        )
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
    )

    parser.add_argument(
        "--dataset-version",
        default="development-v1",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=250,
        help=(
            "Number of NetCDF files processed "
            "per Parquet batch."
        ),
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help=(
            "Process only the first N NetCDF "
            "files. Useful for testing."
        ),
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # Directories
    # --------------------------------------------------------

    profiles_dir = (
        args.output / "profiles"
    )

    measurements_dir = (
        args.output / "measurements"
    )

    metadata_dir = DEFAULT_METADATA

    profiles_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    measurements_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    metadata_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # --------------------------------------------------------
    # Find NetCDF files
    # --------------------------------------------------------

    nc_files = sorted(
        args.input.rglob("*.nc")
    )

    if args.limit is not None:

        nc_files = nc_files[
            :args.limit
        ]

    print()
    print("=" * 70)
    print("MERIS ARGO → PARQUET BATCH INGESTION")
    print("=" * 70)
    print(
        f"Input:           {args.input}"
    )
    print(
        f"Output:          {args.output}"
    )
    print(
        f"Dataset version: {args.dataset_version}"
    )
    print(
        f"Files to process: {len(nc_files):,}"
    )
    print(
        f"Batch size:       {args.batch_size:,}"
    )
    print("=" * 70)
    print()

    if not nc_files:

        print(
            "ERROR: No NetCDF files found."
        )

        return

    # --------------------------------------------------------
    # Counters
    # --------------------------------------------------------

    profile_id = 0
    measurement_id = 0

    total_profiles = 0
    total_measurements = 0
    total_errors = 0

    profile_rows = []
    measurement_rows = []
    errors = []

    batch_number = 0

    # --------------------------------------------------------
    # Process
    # --------------------------------------------------------

    for index, nc_path in enumerate(
        nc_files,
        start=1,
    ):

        print(
            f"[{index:>6}/{len(nc_files):<6}] "
            f"{nc_path.name}"
        )

        before_profiles = len(
            profile_rows
        )

        before_measurements = len(
            measurement_rows
        )

        profile_id, measurement_id = (
            process_file(
                nc_path,
                profile_rows,
                measurement_rows,
                errors,
                args.dataset_version,
                profile_id,
                measurement_id,
            )
        )

        total_profiles += (
            len(profile_rows)
            - before_profiles
        )

        total_measurements += (
            len(measurement_rows)
            - before_measurements
        )

        # ----------------------------------------------------
        # Write batch
        # ----------------------------------------------------

        if (
            index % args.batch_size == 0
            or index == len(nc_files)
        ):

            write_batch(
                profile_rows,
                measurement_rows,
                profiles_dir,
                measurements_dir,
                batch_number,
            )

            print(
                f"       → batch {batch_number:05d} written"
                f" | profiles={len(profile_rows):,}"
                f" | measurements={len(measurement_rows):,}"
            )

            batch_number += 1

            profile_rows.clear()
            measurement_rows.clear()

    total_errors = len(errors)

    # --------------------------------------------------------
    # Manifest
    # --------------------------------------------------------

    manifest = {
        "dataset_version":
            args.dataset_version,

        "generated_at_utc":
            datetime.now(
                timezone.utc
            ).isoformat(),

        "input_directory":
            str(args.input),

        "files_processed":
            len(nc_files),

        "batches_written":
            batch_number,

        "profiles_written":
            total_profiles,

        "measurements_written":
            total_measurements,

        "failed_files":
            total_errors,

        "batch_size":
            args.batch_size,

        "outputs": {
            "profiles":
                str(profiles_dir),

            "measurements":
                str(measurements_dir),
        },
    }

    manifest_path = (
        metadata_dir
        / "ingestion_manifest.json"
    )

    with manifest_path.open(
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            manifest,
            f,
            indent=2,
        )

    # --------------------------------------------------------
    # Error report
    # --------------------------------------------------------

    if errors:

        errors_path = (
            metadata_dir
            / "ingestion_errors.json"
        )

        with errors_path.open(
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                errors,
                f,
                indent=2,
            )

    # --------------------------------------------------------
    # Final report
    # --------------------------------------------------------

    print()
    print("=" * 70)
    print("INGESTION COMPLETE")
    print("=" * 70)
    print(
        f"Files processed:   {len(nc_files):,}"
    )
    print(
        f"Batches written:   {batch_number:,}"
    )
    print(
        f"Profiles:           {total_profiles:,}"
    )
    print(
        f"Measurements:       {total_measurements:,}"
    )
    print(
        f"Failed files:       {total_errors:,}"
    )
    print()
    print(
        f"Profiles output:    {profiles_dir}"
    )
    print(
        f"Measurements:       {measurements_dir}"
    )
    print(
        f"Manifest:           {manifest_path}"
    )
    print("=" * 70)


if __name__ == "__main__":
    main()