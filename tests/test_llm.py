from unittest.mock import MagicMock, patch

import httpx2
import pytest
from openai import APITimeoutError

from app.clients.llm import (
    EMBEDDING_MODEL_NAME,
    MODEL_NAME,
    LLMUnavailableError,
    ask_llm,
    embed_texts,
)


def test_ask_llm_returns_text():
    with patch("app.clients.llm.client") as fake_client:
        fake_client.responses.create.return_value.output_text = "가짜 답변"

        answer = ask_llm(instructions="규칙", prompt="진료 시간이 언제예요?")

    assert answer == "가짜 답변"
    fake_client.responses.create.assert_called_once_with(
        model=MODEL_NAME,
        instructions="규칙",
        input="진료 시간이 언제예요?",
    )


def test_openai_error_llm_unavailable():
    timeout_error = APITimeoutError(
        request=httpx2.Request("POST", "https://api.openai.com")
    )

    with patch("app.clients.llm.client") as fake_client:
        fake_client.responses.create.side_effect = timeout_error

        with pytest.raises(LLMUnavailableError):
            ask_llm(instructions="규칙", prompt="진료 시간이 언제예요?")


def test_embed_texts_return_vectors():
    with patch("app.clients.llm.client") as fake_client:
        fake_client.embeddings.create.return_value.data = [
            MagicMock(embedding=[0.1, 0.2]),
            MagicMock(embedding=[0.3, 0.4]),
        ]

        embeddings = embed_texts(["진료 시간", "주차"])

    assert embeddings == [[0.1, 0.2], [0.3, 0.4]]
    fake_client.embeddings.create.assert_called_once_with(
        model=EMBEDDING_MODEL_NAME,
        input=["진료 시간", "주차"],
    )


def test_embed_error_llm_unavailable():
    TimeoutError = APITimeoutError(
        request=httpx2.Request("POST", "https://api.openai.com")
    )

    with patch("app.clients.llm.client") as fake_client:
        fake_client.embeddings.create.side_effect = TimeoutError

        with pytest.raises(LLMUnavailableError):
            embed_texts(["진료 시간"])
