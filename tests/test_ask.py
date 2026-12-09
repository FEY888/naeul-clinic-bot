from unittest.mock import patch

from fastapi.testclient import TestClient

from app.clients.llm import LLMUnavailableError
from app.main import app

client = TestClient(app)


def test_ask_returns_answer():
    with patch("app.routers.ask.ask_llm", return_value="가짜 답변") as fake_ask_llm:
        response = client.post("/ask", json={"question": "진료 시간이 언제예요?"})

    assert response.status_code == 200
    assert response.json() == {"answer": "가짜 답변"}
    fake_ask_llm.assert_called_once_with("진료 시간이 언제예요?")


# 빈 질문시 min_length = 1 이기때문에 호출이 안되어야 한다.
def test_empty_question_rejected():
    with patch("app.routers.ask.ask_llm") as fake_ask_llm:
        response = client.post("/ask", json={"question": ""})

    assert response.status_code == 422
    fake_ask_llm.assert_not_called()


def test_ask_returns_503_llm_unavailable():
    with patch("app.routers.ask.ask_llm", side_effect=LLMUnavailableError):
        response = client.post("/ask", json={"question": "진료 시간이 언제예요?"})

    assert response.status_code == 503
