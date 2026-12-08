from fastapi import APIRouter

from app.clients.llm import ask_llm
from app.schemas import AskRequest, AskResponse

router = APIRouter()


@router.post("/ask")
def ask_question(ask_request: AskRequest) -> AskResponse:
    answer = ask_llm(ask_request.question)
    return AskResponse(answer=answer)
