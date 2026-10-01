from enum import Enum
from typing import Optional

from pydantic import BaseModel, model_validator

from ai.schemas.query_schema import MERISQuery


class ParseStatus(str, Enum):
    READY = "ready"
    CLARIFICATION_REQUIRED = "clarification_required"


class LLMQueryResponse(BaseModel):
    status: ParseStatus

    query: Optional[MERISQuery] = None

    clarification_question: Optional[str] = None

    @model_validator(mode="after")
    def validate_response(self):

        if self.status == ParseStatus.READY:

            if self.query is None:
                raise ValueError(
                    "A ready response must contain a query."
                )

            if self.clarification_question is not None:
                raise ValueError(
                    "A ready response cannot contain a clarification question."
                )

        if self.status == ParseStatus.CLARIFICATION_REQUIRED:

            if not self.clarification_question:
                raise ValueError(
                    "A clarification response must contain a question."
                )

        return self