from unittest.mock import patch

from app.clients.llm import MODEL_NAME, ask_llm


def test_ask_llm_returns_text():
    with patch("app.clients.llm.client") as fake_client:
        fake_client.responses.create.return_value.output_text = "가짜 답변"

        answer = ask_llm("진료 시간이 언제예요?")

    assert answer == "가짜 답변"
    fake_client.responses.create.assert_called_once_with(
        model=MODEL_NAME,
        input="진료 시간이 언제예요?",
    )
