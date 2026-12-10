from app.models import StoredChunk

INSTRUCTIONS = """너는 안산 나을한의원 안내 도우미다.
아래 [자료]에 있는 내용으로만 답한다.
[자료]에 없는 내용이면 "나을한의원 안내문에 없는 내용이에요. 한의원으로 직접 문의해 주세요." 라고 답한다.
진단, 처방, 증상 상담은 하지 않고, 한의원에 내원해서 진료 받아 보시라고 안내한다.
마크다운 기호 없이 두세 문장으로 짧게 답한다."""


def build_prompt(question: str, chunks: list[StoredChunk]) -> str:
    sections = []
    for chunk in chunks:
        sections.append(f"## {chunk.title}\n{chunk.content}")
    material = "\n\n".join(sections)

    return f"[자료]\n{material}\n\n[질문]\n{question}"
