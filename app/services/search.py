from sqlmodel import Session, select

from app.models import StoredChunk

SEARCH_LIMIT = 3


def find_similar_chunks(
    session: Session, question_vector: list[float]
) -> list[StoredChunk]:
    statement = (
        select(StoredChunk)
        .order_by(StoredChunk.embedding.cosine_distance(question_vector))
        .limit(SEARCH_LIMIT)
    )
    return list(session.exec(statement))
