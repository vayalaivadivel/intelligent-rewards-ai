import uuid

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from rag_service.models.document_chunk import DocumentChunk
from rag_service.services.chunking_service import TextChunk


class DocumentChunkRepository:

    @staticmethod
    def create_chunks(
        db: Session,
        document_id: uuid.UUID,
        chunks: list[TextChunk],
    ) -> list[DocumentChunk]:
        records = [
            DocumentChunk(
                id=uuid.uuid4(),
                document_id=document_id,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                token_count=chunk.token_count,
            )
            for chunk in chunks
        ]

        db.add_all(records)
        db.flush()

        return records

    @staticmethod
    def get_by_document_id(
        db: Session,
        document_id: uuid.UUID,
    ) -> list[DocumentChunk]:
        statement = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def get_by_id(
        db: Session,
        chunk_id: uuid.UUID,
    ) -> DocumentChunk | None:
        return db.get(DocumentChunk, chunk_id)

    @staticmethod
    def delete_by_document_id(
        db: Session,
        document_id: uuid.UUID,
    ) -> int:
        statement = delete(DocumentChunk).where(
            DocumentChunk.document_id == document_id
        )

        result = db.execute(statement)
        return result.rowcount or 0
