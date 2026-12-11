from unittest.mock import patch

from fastapi.testclient import TestClient

from app.clients.llm import LLMUnavailableError
from app.main import app
from app.models import StoredChunk
from app.services.guardrail import GUARDRAIL_ANSWER
from app.services.prompt import INSTRUCTIONS

client = TestClient(app)


def test_ask_returns_answer():
    fake_chunks = [StoredChunk(title="주차", content="건물 안 1시간 무료")]

    with (
        patch("app.routers.ask.embed_texts", return_value=[[0.1, 0.2]]),
        patch("app.routers.ask.find_similar_chunks", return_value=fake_chunks),
        patch("app.routers.ask.ask_llm", return_value="가짜 답변") as fake_ask_llm,
    ):
        response = client.post("/ask", json={"question": "주차 돼요?"})

    assert response.status_code == 200
    assert response.json() == {"answer": "가짜 답변"}

    sent_prompt = fake_ask_llm.call_args.kwargs["prompt"]
    assert "건물 안 1시간 무료" in sent_prompt
    assert "question=" not in sent_prompt
    assert fake_ask_llm.call_args.kwargs["instructions"] == INSTRUCTIONS


# 빈 질문시 min_length = 1 이기때문에 호출이 안되어야 한다.
def test_empty_question_rejected():
    with patch("app.routers.ask.ask_llm") as fake_ask_llm:
        response = client.post("/ask", json={"question": ""})

    assert response.status_code == 422
    fake_ask_llm.assert_not_called()


def test_ask_returns_503_llm_unavailable():
    with patch("app.routers.ask.embed_texts", side_effect=LLMUnavailableError):
        response = client.post("/ask", json={"question": "진료 시간이 언제예요?"})

    assert response.status_code == 503


def test_medical_question_not_send_to_llm():
    with (
        patch("app.routers.ask.embed_texts") as fake_embed_texts,
        patch("app.routers.ask.ask_llm") as fake_ask_llm,
    ):
        response = client.post("/ask", json={"question": "배가 아픈데 무슨 병이죠?"})

        assert response.status_code == 200
        assert response.json() == {"answer": GUARDRAIL_ANSWER}
        fake_embed_texts.assert_not_called()
        fake_ask_llm.assert_not_called()
