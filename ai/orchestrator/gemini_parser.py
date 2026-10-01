import os
from pathlib import Path

from google import genai

from ai.schemas.llm_response import LLMQueryResponse


class GeminiQueryParser:
    def __init__(self, model: str | None = None):
        self.model = model or os.getenv(
            "MERIS_GEMINI_MODEL",
            "gemini-3.5-flash-lite",
        )

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY environment variable is not configured."
            )

        self.client = genai.Client(api_key=api_key)

        prompt_path = (
            Path(__file__).resolve().parents[1]
            / "prompts"
            / "query_parser.txt"
        )

        self.system_prompt = prompt_path.read_text(
            encoding="utf-8"
        )

    def parse(self, user_message: str) -> LLMQueryResponse:

        prompt = f"""
{self.system_prompt}

User request:

{user_message}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": LLMQueryResponse,
            },
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return LLMQueryResponse.model_validate_json(
            response.text
        )