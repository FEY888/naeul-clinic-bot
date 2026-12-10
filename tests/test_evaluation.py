from app.services.evaluation import is_hit


def test_hit_found():
    found_titles = ["5. 우황청심원", "0. 한의원 기본 정보", "18. 치료 누적 현황"]

    assert is_hit(expected_sections=[0], found_titles=found_titles)


def test_hit_section_not_found():
    found_titles = ["27. 쌍화탕", "1. 담적병", "13. 생맥산"]

    assert not is_hit(expected_sections=[0], found_titles=found_titles)


# 찾고자 하는 내용의 제목번호가 두 개 일때 하나라도 있으면 통과
def test_hit_any_section_found():
    found_titles = ["20. 공진단 주요 효능"]

    assert is_hit(expected_sections=[6, 20], found_titles=found_titles)


# .을 뺐을 경우
def test_hit_twelve_not_section():
    found_titles = ["12. 태반약침"]

    assert not is_hit(expected_sections=[1], found_titles=found_titles)
