MEDICAL_ADVICE_KEYWORD = [
    "무슨병",
    "진단해",
    "처방해",
    "먹어도돼",
    "먹어도되",
    "받아도돼",
    "받아도되",
    "맞아도돼",
    "맞아도되",
    "괜찮은건가",
    "심각한건가",
    "위험한건가",
]

GUARDRAIL_ANSWER = (
    "증상이나 진단, 처방은 안내해 드릴 수 없어요. "
    "한의원에 내원하셔서 원장님께 진료를 받아 보세요."
)


def is_medical_advice_question(question: str) -> bool:
    compact_question = question.replace(" ", "")
    for keyword in MEDICAL_ADVICE_KEYWORD:
        if keyword in compact_question:
            return True
    return False
