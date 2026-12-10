from openai import APIError, OpenAI

from app.config import settings

MODEL_NAME = "gpt-5.4-mini"
LLM_TIMEOUT_SECONDS = 20
EMBEDDING_MODEL_NAME = "text-embedding-3-small"


class LLMUnavailableError(Exception):
    """GPT를 호출할 수 없을 때 (시간 초과, 키 오류, 서버 장애 등)을 던진다."""


client = OpenAI(api_key=settings.openai_api_key, timeout=LLM_TIMEOUT_SECONDS)


def ask_llm(instructions: str, prompt: str) -> str:
    try:
        response = client.responses.create(
            model=MODEL_NAME,
            instructions=instructions,
            input=prompt,
        )
    except APIError as error:
        raise LLMUnavailableError from error
    return response.output_text


def embed_texts(texts: list[str]) -> list[list[float]]:
    try:
        response = client.embeddings.create(
            model=EMBEDDING_MODEL_NAME,
            input=texts,
        )
    except APIError as error:
        raise LLMUnavailableError from error

    vectors = []

    for item in response.data:
        vectors.append(item.embedding)
    return vectors
