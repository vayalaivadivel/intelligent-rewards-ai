import logging

from sqlalchemy.orm import Session

from rag_service.repositories import DocumentEmbeddingRepository
from rag_service.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)

embedding_service = EmbeddingService()


def search_documents(
    db: Session,
    query: str,
    top_k: int = 5,
) -> dict:
    """Find document chunks semantically similar to the user query."""

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if not 1 <= top_k <= 20:
        raise ValueError("top_k must be between 1 and 20")

    # 1. Generate embedding for the user's question
    query_embedding = embedding_service.generate_embedding(query)

    # 2. Retrieve similar chunks using pgvector
    search_results = DocumentEmbeddingRepository.search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        limit=top_k,
    )

    # 3. Prepare search response
    results = []

    for chunk, cosine_distance in search_results:
        results.append({
            "chunk_id": str(chunk.id),
            "document_id": str(chunk.document_id),
            "chunk_index": chunk.chunk_index,
            "content": chunk.content,
            "cosine_distance": cosine_distance,
            "similarity_score": 1.0 - cosine_distance,
        })

    logger.info(
        "Semantic search completed | result_count=%s top_k=%s",
        len(results),
        top_k,
    )

    return {
        "query": query,
        "total_results": len(results),
        "results": results,
    }
