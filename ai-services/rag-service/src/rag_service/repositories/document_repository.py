import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from rag_service.models.document import Document


class DocumentRepository:

    @staticmethod
    def create(
        db: Session,
        *,
        filename: str,
        content_type: str,
        size_bytes: int,
    ) -> Document:
        document = Document(
            id=uuid.uuid4(),
            filename=filename,
            content_type=content_type,
            size_bytes=size_bytes,
            status="UPLOADED",
        )

        db.add(document)
        db.flush()

        return document

    @staticmethod
    def get_by_id(
        db: Session,
        document_id: uuid.UUID,
    ) -> Document | None:
        statement = select(Document).where(
            Document.id == document_id
        )

        return db.scalar(statement)

    @staticmethod
    def get_all(
        db: Session,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Document]:
        statement = (
            select(Document)
            .order_by(Document.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def update_status(
        db: Session,
        document_id: uuid.UUID,
        status: str,
    ) -> Document | None:
        document = DocumentRepository.get_by_id(
            db,
            document_id,
        )

        if document is None:
            return None

        document.status = status
        db.flush()

        return document

    @staticmethod
    def delete(
        db: Session,
        document_id: uuid.UUID,
    ) -> bool:
        document = DocumentRepository.get_by_id(
            db,
            document_id,
        )

        if document is None:
            return False

        db.delete(document)
        db.flush()

        return True
