from openai import OpenAI

from app.config import settings

MODEL_NAME = "gpt-5.4-mini"

client = OpenAI(api_key=settings.openai_api_key)


def ask_llm(question: str) -> str:
    response = client.responses.create(
        model=MODEL_NAME,
        input=question,
    )
    return response.output_text
