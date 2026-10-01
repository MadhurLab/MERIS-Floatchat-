import os

from ai.orchestrator.llm_parser import LLMQueryParser


def main():

    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY is not configured."
        )

    parser = LLMQueryParser()

    # --------------------------------------------------------
    # TEST 1
    # --------------------------------------------------------

    response = parser.parse(
        "What is the average temperature "
        "between 500 and 1000 dbar?"
    )

    print("=" * 60)
    print("TEST 1 — AVERAGE TEMPERATURE")
    print("=" * 60)

    print(
        response.model_dump_json(
            indent=2
        )
    )

    assert response.status.value == "ready"
    assert response.query is not None

    assert (
        response.query.operation.value
        == "average"
    )

    assert (
        response.query.variables[0].value
        == "temperature"
    )

    assert (
        response.query.filters.pressure.min_pressure
        == 500
    )

    assert (
        response.query.filters.pressure.max_pressure
        == 1000
    )

    # --------------------------------------------------------
    # TEST 2
    # --------------------------------------------------------

    response = parser.parse(
        "Show me salinity from 10N to 20N "
        "and 60E to 70E."
    )

    print("\n" + "=" * 60)
    print("TEST 2 — SPATIAL SALINITY")
    print("=" * 60)

    print(
        response.model_dump_json(
            indent=2
        )
    )

    assert response.status.value == "ready"
    assert response.query is not None

    assert (
        response.query.variables[0].value
        == "salinity"
    )

    assert (
        response.query.filters.spatial.latitude_min
        == 10
    )

    assert (
        response.query.filters.spatial.latitude_max
        == 20
    )

    assert (
        response.query.filters.spatial.longitude_min
        == 60
    )

    assert (
        response.query.filters.spatial.longitude_max
        == 70
    )

    # --------------------------------------------------------
    # TEST 3
    # --------------------------------------------------------

    response = parser.parse(
        "Show the temperature profile "
        "for float 1901517."
    )

    print("\n" + "=" * 60)
    print("TEST 3 — FLOAT PROFILE")
    print("=" * 60)

    print(
        response.model_dump_json(
            indent=2
        )
    )

    assert response.status.value == "ready"
    assert response.query is not None

    assert (
        response.query.operation.value
        == "profile"
    )

    assert (
        response.query.filters.platform.platform_number
        == "1901517"
    )

    # --------------------------------------------------------
    # TEST 4
    # --------------------------------------------------------

    response = parser.parse(
        "Show temperature at 500 meters."
    )

    print("\n" + "=" * 60)
    print("TEST 4 — AMBIGUOUS DEPTH")
    print("=" * 60)

    print(
        response.model_dump_json(
            indent=2
        )
    )

    assert (
        response.status.value
        == "clarification_required"
    )

    assert (
        response.clarification_question
        is not None
    )

    # --------------------------------------------------------
    # SUCCESS
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("ALL LLM QUERY PARSER TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()