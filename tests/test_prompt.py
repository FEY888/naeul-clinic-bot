from app.models import StoredChunk
from app.services.prompt import build_prompt

# 찾은 조각이 결과에 들어 있어야 하고 질문에 결과가 들어있어야 한다.


def test_prompt_has_chunks():
    chunks = [
        StoredChunk(title="진료 시간", content="평일 9시"),
        StoredChunk(title="주차", content="건물 안"),
    ]

    prompt = build_prompt(question="주차 돼요?", chunks=chunks)

    assert "## 진료 시간\n평일 9시" in prompt
    assert "## 주차\n건물 안" in prompt


def test_prompt_has_question():
    prompt = build_prompt(question="주차 돼요?", chunks=[])

    assert "[질문]\n주차 돼요?" in prompt
