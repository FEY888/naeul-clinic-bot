from fastapi import APIRouter, HTTPException, status

from app.clients.llm import LLMUnavailableError, ask_llm, embed_texts
from app.db import SessionDep
from app.schemas import AskRequest, AskResponse
from app.services.guardrail import GUARDRAIL_ANSWER, is_medical_advice_question
from app.services.prompt import INSTRUCTIONS, build_prompt
from app.services.search import find_similar_chunks

router = APIRouter()


@router.post("/ask")
def ask_question(ask_request: AskRequest, session: SessionDep) -> AskResponse:
    if is_medical_advice_question(ask_request.question):
        return AskResponse(answer=GUARDRAIL_ANSWER)
    try:
        question_vector = embed_texts([ask_request.question])[0]
        chunks = find_similar_chunks(session=session, question_vector=question_vector)
        prompt = build_prompt(question=ask_request.question, chunks=chunks)
        answer = ask_llm(instructions=INSTRUCTIONS, prompt=prompt)
    except LLMUnavailableError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="지금은 답변 할 수 없어요. 잠시 후 다시 시도해 주세요.",
        )
    return AskResponse(answer=answer)
