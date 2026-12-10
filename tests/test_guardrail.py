from app.services.guardrail import is_medical_advice_question


def test_blocks_disease_question():
    assert is_medical_advice_question("배가 아픈데 무슨 병이에요?")


def test_blocks_permission_question():
    assert is_medical_advice_question("배 아픈데 침 맞아도 되나요?")


def test_ignore_spacing():
    assert is_medical_advice_question("공진단 먹어도돼요?")


def test_allows_info_question():
    assert not is_medical_advice_question("주차 돼요?")
    assert not is_medical_advice_question("공진단 얼마에요?")
