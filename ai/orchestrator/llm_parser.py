import os
from pathlib import Path

from openai import OpenAI

from ai.schemas.llm_response import LLMQueryResponse


class LLMQueryParser:
    """
    Converts natural-language MERIS requests into a validated
    structured LLMQueryResponse.

    The model is responsible for language understanding.
    Pydantic is responsible for schema validation.
    Scientific execution is handled downstream by MERIS C++.
    """

    def __init__(
        self,
        model: str | None = None
    ):

        self.model = (
            model
            or os.getenv(
                "MERIS_LLM_MODEL",
                "gpt-5.6-luna"
            )
        )

        self.client = OpenAI()

        prompt_path = (
            Path(__file__)
            .resolve()
            .parents[1]
            / "prompts"
            / "query_parser.txt"
        )

        self.system_prompt = (
            prompt_path.read_text(
                encoding="utf-8"
            )
        )

    def parse(
        self,
        user_message: str
    ) -> LLMQueryResponse:

        response = self.client.responses.parse(
            model=self.model,

            input=[
                {
                    "role": "system",
                    "content": self.system_prompt,
                },
                {
                    "role": "user",
                    "content": user_message,
                },
            ],

            text_format=LLMQueryResponse,
        )

        parsed = response.output_parsed

        if parsed is None:
            raise RuntimeError(
                "The LLM did not return a structured MERIS response."
            )

        return parsed