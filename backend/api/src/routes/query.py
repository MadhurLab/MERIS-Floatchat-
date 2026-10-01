from fastapi import APIRouter
from pydantic import BaseModel

from ai.orchestrator.gemini_parser import GeminiQueryParser
from ai.orchestrator.meris_executor import MERISExecutor


router = APIRouter()


class QueryRequest(BaseModel):
    message: str


@router.post("/query")
def query_meris(request: QueryRequest):

    parser = GeminiQueryParser()

    parsed = parser.parse(
        request.message
    )

    executor = MERISExecutor()

    result = executor.execute(
        parsed
    )

    return {
        "user_message": request.message,
        "parsed_query": parsed.model_dump(
            mode="json"
        ),
        "result": result,
    }