from fastapi import APIRouter
from pydantic import BaseModel

from ai.orchestrator.rule_parser import RuleBasedQueryParser
from ai.orchestrator.meris_executor import MERISExecutor

router = APIRouter()


class QueryRequest(BaseModel):
    message: str


@router.post("/query")
def query_meris(request: QueryRequest):
    parser = RuleBasedQueryParser()
    parsed = parser.parse(request.message)

    if parsed.status.value == "clarification_required":
        return {
            "user_message": request.message,
            "parsed_query": parsed.model_dump(mode="json"),
            "result": {
                "success": False,
                "stage": "clarification",
                "clarification_question": parsed.clarification_question,
            },
        }

    executor = MERISExecutor()
    result = executor.execute(parsed)

    return {
        "user_message": request.message,
        "parsed_query": parsed.model_dump(mode="json"),
        "result": result,
    }
