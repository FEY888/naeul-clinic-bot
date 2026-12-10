import json
from pathlib import Path

from sqlmodel import Session

from app.clients.llm import embed_texts
from app.db import engine
from app.services.evaluation import is_hit
from app.services.search import find_similar_chunks

EVAL_QUESTIONS_PATH = Path("data/eval_questions.json")


def evaluate_search() -> None:
    eval_questions = json.loads(EVAL_QUESTIONS_PATH.read_text(encoding="utf-8"))

    hit_count = 0
    with Session(engine) as session:
        for item in eval_questions:
            vector = embed_texts([item["question"]])[0]
            chunks = find_similar_chunks(session=session, question_vector=vector)

            found_titles = []
            for chunk in chunks:
                found_titles.append(chunk.title)

            if is_hit(
                expected_sections=item["expected_sections"], found_titles=found_titles
            ):
                hit_count += 1
            else:
                print(f"놓침: {item['question']} → {found_titles}")

    print(f"Hit Rate@3: {hit_count}/{len(eval_questions)}")


if __name__ == "__main__":
    evaluate_search()
