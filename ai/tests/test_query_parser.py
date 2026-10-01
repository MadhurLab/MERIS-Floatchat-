from ai.orchestrator.query_parser import QueryParser


def print_query(title, query):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    print(query.model_dump_json(indent=2))


def main():

    parser = QueryParser()

    # --------------------------------------------------------
    # TEST 1
    # --------------------------------------------------------

    query = parser.parse(
        "What is the average temperature "
        "between 500 and 1000 dbar?"
    )

    print_query(
        "TEST 1 — Average Temperature",
        query
    )

    assert query.operation.value == "average"
    assert query.variables[0].value == "temperature"
    assert query.filters.pressure.min_pressure == 500
    assert query.filters.pressure.max_pressure == 1000

    # --------------------------------------------------------
    # TEST 2
    # --------------------------------------------------------

    query = parser.parse(
        "Show salinity from 10N to 20N "
        "and 60E to 70E."
    )

    print_query(
        "TEST 2 — Spatial Salinity",
        query
    )

    assert query.variables[0].value == "salinity"

    assert (
        query.filters.spatial.latitude_min == 10
    )

    assert (
        query.filters.spatial.latitude_max == 20
    )

    assert (
        query.filters.spatial.longitude_min == 60
    )

    assert (
        query.filters.spatial.longitude_max == 70
    )

    # --------------------------------------------------------
    # TEST 3
    # --------------------------------------------------------

    query = parser.parse(
        "Show the temperature profile "
        "for float 1901517."
    )

    print_query(
        "TEST 3 — Float Profile",
        query
    )

    assert query.operation.value == "profile"

    assert (
        query.filters.platform.platform_number
        == "1901517"
    )

    assert (
        query.visualization.type.value
        == "profile"
    )

    # --------------------------------------------------------
    # TEST 4
    # --------------------------------------------------------

    query = parser.parse(
        "Find the maximum temperature "
        "between 0 and 100 dbar."
    )

    print_query(
        "TEST 4 — Maximum Temperature",
        query
    )

    assert query.operation.value == "maximum"

    assert (
        query.filters.pressure.min_pressure
        == 0
    )

    assert (
        query.filters.pressure.max_pressure
        == 100
    )

    # --------------------------------------------------------
    # TEST 5
    # --------------------------------------------------------

    query = parser.parse(
        "Show adjusted temperature "
        "between 500 and 1000 dbar "
        "using all measurements."
    )

    print_query(
        "TEST 5 — Adjusted + ALL QC",
        query
    )

    assert (
        query.measurement_mode.value
        == "adjusted"
    )

    assert (
        query.qc_policy.value
        == "all"
    )

    # --------------------------------------------------------
    # SUCCESS
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("ALL QUERY PARSER TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()