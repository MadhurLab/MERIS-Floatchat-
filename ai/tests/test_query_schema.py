from ai.schemas.query_schema import (
    MERISQuery,
    Variable,
    Operation,
    MeasurementMode,
    QCPolicy,
)


def main():

    query = MERISQuery(
        variables=[
            Variable.TEMPERATURE
        ],

        filters={
            "spatial": {
                "latitude_min": 5,
                "latitude_max": 25,
                "longitude_min": 50,
                "longitude_max": 80,
            },

            "pressure": {
                "min_pressure": 500,
                "max_pressure": 1000,
                "unit": "dbar",
            },

            "platform": {
                "platform_number": "1901517"
            },
        },

        measurement_mode=MeasurementMode.RAW,

        qc_policy=QCPolicy.GOOD,

        operation=Operation.AVERAGE,

        visualization={
            "type": "profile"
        },
    )

    print("========================================")
    print("MERIS AI QUERY SCHEMA TEST")
    print("========================================")

    print("\nVariables:")
    print(query.variables)

    print("\nOperation:")
    print(query.operation)

    print("\nLatitude:")
    print(
        query.filters.spatial.latitude_min,
        "to",
        query.filters.spatial.latitude_max
    )

    print("\nLongitude:")
    print(
        query.filters.spatial.longitude_min,
        "to",
        query.filters.spatial.longitude_max
    )

    print("\nPressure:")
    print(
        query.filters.pressure.min_pressure,
        "to",
        query.filters.pressure.max_pressure,
        query.filters.pressure.unit
    )

    print("\nPlatform:")
    print(
        query.filters.platform.platform_number
    )

    print("\nQC:")
    print(query.qc_policy)

    print("\nMeasurement mode:")
    print(query.measurement_mode)

    print("\nVisualization:")
    print(query.visualization.type)

    print("\nJSON:")
    print(query.model_dump_json(indent=2))

    print("\n========================================")
    print("VALID QUERY")
    print("========================================")


if __name__ == "__main__":
    main()