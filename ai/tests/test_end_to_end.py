from ai.orchestrator.gemini_parser import GeminiQueryParser
from ai.orchestrator.meris_executor import MERISExecutor


def main():

    print("\n" + "=" * 70)
    print("MERIS END-TO-END TEST")
    print("=" * 70)

    user_message = (
        "What is the average temperature "
        "between 500 and 1000 dbar?"
    )

    print("\nUser:")
    print(user_message)

    parser = GeminiQueryParser()

    print("\n[1] Gemini parsing...")

    llm_response = parser.parse(
        user_message
    )

    print(
        "Status:",
        llm_response.status.value
    )

    if llm_response.query:

        print("\nStructured MERIS query:")

        print(
            llm_response.query.model_dump_json(
                indent=2
            )
        )

    executor = MERISExecutor()

    print("\n[2] C++ MERIS execution...")

    result = executor.execute(
        llm_response
    )

    print("\n[3] Result:")

    print(
        __import__("json").dumps(
            result,
            indent=2
        )
    )

    print("\n" + "=" * 70)
    print("END-TO-END TEST COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()