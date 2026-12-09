from unittest.mock import patch

import httpx2
import pytest
from openai import APITimeoutError

from app.clients.llm import MODEL_NAME, LLMUnavailableError, ask_llm


def test_ask_llm_returns_text():
    with patch("app.clients.llm.client") as fake_client:
        fake_client.responses.create.return_value.output_text = "가짜 답변"

        answer = ask_llm("진료 시간이 언제예요?")

    assert answer == "가짜 답변"
    fake_client.responses.create.assert_called_once_with(
        model=MODEL_NAME,
        input="진료 시간이 언제예요?",
    )


def test_openai_error_llm_unavailable():
    timeout_error = APITimeoutError(
        request=httpx2.Request("POST", "https://api.openai.com")
    )

    with patch("app.clients.llm.client") as fake_client:
        fake_client.responses.create.side_effect = timeout_error

        with pytest.raises(LLMUnavailableError):
            ask_llm("진료 시간이 언제예요?")
