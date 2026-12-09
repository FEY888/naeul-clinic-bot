from fastapi import APIRouter, HTTPException, status

from app.clients.llm import LLMUnavailableError, ask_llm
from app.schemas import AskRequest, AskResponse

router = APIRouter()


@router.post("/ask")
def ask_question(ask_request: AskRequest) -> AskResponse:
    try:
        answer = ask_llm(ask_request.question)
    except LLMUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="지금은 답변 할 수 없어요. 잠시 후 다시 시도해 주세요.",
        )
    return AskResponse(answer=answer)
