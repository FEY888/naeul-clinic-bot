from pathlib import Path

from sqlmodel import Session, delete

from app.clients.llm import embed_texts
from app.db import engine
from app.models import StoredChunk, create_tables
from app.services.chunking import split_into_subsection_chunks

BROCHURE_PATH = Path("data/brochure.md")


def load_brochure() -> None:
    brochure_text = BROCHURE_PATH.read_text(encoding="utf-8")
    chunks = split_into_subsection_chunks(brochure_text)

    contents = []
    for chunk in chunks:
        contents.append(f"{chunk.title}\n{chunk.content}")

    vectors = embed_texts(contents)

    create_tables()
    with Session(engine) as session:
        session.exec(delete(StoredChunk))

        for chunk, vector in zip(chunks, vectors):
            session.add(
                StoredChunk(title=chunk.title, content=chunk.content, embedding=vector)
            )

        session.commit()

    print(f"{len(chunks)}개 조각을 저장했습니다.")


if __name__ == "__main__":
    load_brochure()
