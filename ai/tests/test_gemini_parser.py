from ai.orchestrator.gemini_parser import GeminiQueryParser


def main():
    parser = GeminiQueryParser()

    print("\n" + "=" * 60)
    print("MERIS GEMINI QUERY PARSER TEST")
    print("=" * 60)

    tests = [
        "What is the average temperature between 500 and 1000 dbar?",

        "Show the average salinity between 10 and 20 degrees north "
        "and 60 to 70 degrees east.",

        "Show me the temperature profile for float 1901517.",

        "Show temperature at 500 meters.",
    ]

    for index, user_message in enumerate(tests, start=1):

        print(f"\nTEST {index}")
        print("-" * 60)
        print("User:", user_message)

        response = parser.parse(user_message)

        print("\nStatus:")
        print(response.status.value)

        if response.query:
            print("\nQuery:")
            print(
                response.query.model_dump_json(
                    indent=2
                )
            )

        if response.clarification_question:
            print("\nClarification:")
            print(response.clarification_question)

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()