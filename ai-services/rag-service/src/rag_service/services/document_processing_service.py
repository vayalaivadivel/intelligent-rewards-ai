import logging

from sqlalchemy.orm import Session

from rag_service.repositories import (
    DocumentRepository,
    DocumentChunkRepository,
    DocumentEmbeddingRepository,
)
from rag_service.services.document_service import validate_document
from rag_service.services.text_extraction_service import extract_text
from rag_service.services.chunking_service import ChunkingService
from rag_service.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)

chunking_service = ChunkingService()
embedding_service = EmbeddingService()


async def process_document_upload(
    db: Session,
    file,
) -> dict:
    """Validate, extract, chunk, embed and persist an uploaded document."""

    try:
        # 1. Validate uploaded document
        metadata = await validate_document(file)

        # 2. Extract document text
        extracted_text = await extract_text(file)

        # 3. Persist document metadata
        document = DocumentRepository.create(
            db,
            filename=metadata["filename"],
            content_type=metadata["content_type"],
            size_bytes=metadata["size_bytes"],
        )

        # 4. Generate text chunks
        chunks = chunking_service.chunk_text(extracted_text)

        if not chunks:
            raise ValueError("No text chunks generated from the document")

        # 5. Persist chunks
        saved_chunks = DocumentChunkRepository.create_chunks(
            db,
            document.id,
            chunks,
        )

        # 6. Generate embeddings in one batch API request
        chunk_texts = [chunk.content for chunk in saved_chunks]
        embeddings = embedding_service.generate_embeddings(chunk_texts)

        # 7. Persist embeddings against their respective chunks
        for chunk, embedding in zip(saved_chunks, embeddings, strict=True):
            DocumentEmbeddingRepository.create(
                db,
                chunk_id=chunk.id,
                embedding=embedding,
                embedding_model=embedding_service.model,
            )

        # 8. Update processing status after all embeddings are saved
        document.status = "EMBEDDED"

        # 9. Commit the complete transaction
        db.commit()
        db.refresh(document)

        logger.info(
            "Document processed successfully: "
            "document_id=%s filename=%s chunk_count=%s embedding_count=%s",
            document.id,
            document.filename,
            len(saved_chunks),
            len(embeddings),
        )

        return {
            "document_id": str(document.id),
            "filename": document.filename,
            "content_type": document.content_type,
            "size_bytes": document.size_bytes,
            "extracted_text": extracted_text,
            "status": document.status,
        }

    except Exception:
        db.rollback()
        logger.exception("Document processing failed")
        raise
