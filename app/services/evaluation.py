from pydantic import BaseModel


class EvalQuestion(BaseModel):
    question: str
    expected_sections: list[int]


# 답변 검색 결과에 정답 section이 있는지  검사
def is_hit(expected_sections: list[int], found_titles: list[str]) -> bool:
    for title in found_titles:
        for section in expected_sections:
            if title.startswith(f"{section}."):
                return True
    return False
