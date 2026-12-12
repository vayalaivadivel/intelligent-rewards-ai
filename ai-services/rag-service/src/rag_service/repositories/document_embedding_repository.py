import uuid

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from rag_service.models.document_embedding import DocumentEmbedding


class DocumentEmbeddingRepository:
    @staticmethod
    def search_similar_chunks(
        db: Session,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[tuple]:
        """Retrieve the most semantically similar document chunks."""

        from rag_service.models.document_chunk import DocumentChunk

        distance = DocumentEmbedding.embedding.cosine_distance(
            query_embedding
        ).label("distance")

        statement = (
            select(DocumentChunk, distance)
            .join(
                DocumentEmbedding,
                DocumentEmbedding.chunk_id == DocumentChunk.id,
            )
            .order_by(distance)
            .limit(limit)
        )

        results = db.execute(statement).all()

        return [
            (chunk, float(distance))
            for chunk, distance in results
        ]


    @staticmethod
    def create(
        db: Session,
        *,
        chunk_id: uuid.UUID,
        embedding: list[float],
        embedding_model: str,
    ) -> DocumentEmbedding:

        record = DocumentEmbedding(
            id=uuid.uuid4(),
            chunk_id=chunk_id,
            embedding=embedding,
            embedding_model=embedding_model,
            dimensions=len(embedding),
        )

        db.add(record)
        db.flush()

        return record

    @staticmethod
    def get_by_chunk_id(
        db: Session,
        chunk_id: uuid.UUID,
    ) -> DocumentEmbedding | None:

        statement = select(DocumentEmbedding).where(
            DocumentEmbedding.chunk_id == chunk_id
        )

        return db.scalar(statement)

    @staticmethod
    def get_by_id(
        db: Session,
        embedding_id: uuid.UUID,
    ) -> DocumentEmbedding | None:

        return db.get(DocumentEmbedding, embedding_id)

    @staticmethod
    def delete_by_chunk_id(
        db: Session,
        chunk_id: uuid.UUID,
    ) -> int:

        statement = delete(DocumentEmbedding).where(
            DocumentEmbedding.chunk_id == chunk_id
        )

        result = db.execute(statement)

        return result.rowcount or 0
