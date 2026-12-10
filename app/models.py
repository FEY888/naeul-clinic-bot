from pgvector.sqlalchemy import Vector
from sqlmodel import Column, Field, SQLModel, text

from app.db import engine

EMBEDDING_DIMENSIONS = 1536


class StoredChunk(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    content: str
    embedding: list[float] = Field(
        sa_column=Column(Vector(EMBEDDING_DIMENSIONS), nullable=False)
    )


def create_tables() -> None:
    with engine.connect() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        connection.commit()
    SQLModel.metadata.create_all(engine)
