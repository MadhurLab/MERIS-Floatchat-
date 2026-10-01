from pathlib import Path
import sys

from netCDF4 import Dataset


def inspect_netcdf(file_path: str) -> None:
    path = Path(file_path)

    if not path.exists():
        print(f"ERROR: File does not exist:")
        print(f"  {path}")
        return

    if path.suffix.lower() != ".nc":
        print(f"ERROR: Expected a .nc file, got: {path.name}")
        return

    print("=" * 70)
    print("MERIS — ARGO NETCDF INSPECTOR")
    print("=" * 70)

    print(f"\nFile:")
    print(f"  {path}")

    print("\nFile size:")
    print(f"  {path.stat().st_size:,} bytes")

    with Dataset(path, "r") as nc:

        # ---------------------------------------------------------
        # Dimensions
        # ---------------------------------------------------------
        print("\n" + "-" * 70)
        print("DIMENSIONS")
        print("-" * 70)

        for name, dimension in nc.dimensions.items():
            print(f"  {name}: {len(dimension)}")

        # ---------------------------------------------------------
        # Global attributes
        # ---------------------------------------------------------
        print("\n" + "-" * 70)
        print("GLOBAL ATTRIBUTES")
        print("-" * 70)

        for attribute in nc.ncattrs():
            value = getattr(nc, attribute)
            print(f"  {attribute}: {value}")

        # ---------------------------------------------------------
        # Variables
        # ---------------------------------------------------------
        print("\n" + "-" * 70)
        print("VARIABLES")
        print("-" * 70)

        for name, variable in nc.variables.items():

            print(f"\n  [{name}]")

            print(f"    dimensions : {variable.dimensions}")
            print(f"    shape      : {variable.shape}")
            print(f"    dtype      : {variable.dtype}")

            if hasattr(variable, "units"):
                print(f"    units      : {variable.units}")

            if hasattr(variable, "long_name"):
                print(f"    long_name  : {variable.long_name}")

            if hasattr(variable, "_FillValue"):
                print(f"    _FillValue : {variable._FillValue}")

            if hasattr(variable, "missing_value"):
                print(f"    missing    : {variable.missing_value}")

            if hasattr(variable, "valid_min"):
                print(f"    valid_min  : {variable.valid_min}")

            if hasattr(variable, "valid_max"):
                print(f"    valid_max  : {variable.valid_max}")

        # ---------------------------------------------------------
        # Important ARGO variables
        # ---------------------------------------------------------
        important_variables = [
            "PLATFORM_NUMBER",
            "CYCLE_NUMBER",
            "JULD",
            "LATITUDE",
            "LONGITUDE",
            "PRES",
            "TEMP",
            "PSAL",
            "PRES_QC",
            "TEMP_QC",
            "PSAL_QC",
            "PRES_ADJUSTED",
            "TEMP_ADJUSTED",
            "PSAL_ADJUSTED",
            "PRES_ADJUSTED_QC",
            "TEMP_ADJUSTED_QC",
            "PSAL_ADJUSTED_QC",
            "DATA_MODE",
            "DATA_CENTRE",
        ]

        print("\n" + "-" * 70)
        print("IMPORTANT ARGO VARIABLES")
        print("-" * 70)

        for name in important_variables:

            if name not in nc.variables:
                print(f"\n  {name}: NOT PRESENT")
                continue

            variable = nc.variables[name]

            print(f"\n  {name}")
            print(f"    dimensions : {variable.dimensions}")
            print(f"    shape      : {variable.shape}")
            print(f"    dtype      : {variable.dtype}")

            if hasattr(variable, "units"):
                print(f"    units      : {variable.units}")

            if hasattr(variable, "_FillValue"):
                print(f"    _FillValue : {variable._FillValue}")

            # Print a small sample only.
            try:
                data = variable[:]

                print(f"    sample     : {data.flatten()[:10]}")

            except Exception as error:
                print(f"    sample     : <unable to read: {error}>")

    print("\n" + "=" * 70)
    print("INSPECTION COMPLETE")
    print("=" * 70)


def main():
    if len(sys.argv) != 2:
        print("Usage:")
        print(
            '  python scripts/data/inspect_netcdf.py '
            '"path\\to\\file.nc"'
        )
        sys.exit(1)

    inspect_netcdf(sys.argv[1])


if __name__ == "__main__":
    main()