import logging

from sqlalchemy.orm import Session

from rag_service.core.config import get_settings
from rag_service.services.llm_service import llm_service
from rag_service.services.semantic_search_service import search_documents

logger = logging.getLogger(__name__)


def ask_question(
    db: Session,
    question: str,
    top_k: int = 5,
) -> dict:
    """Retrieve relevant documents and generate an LLM answer."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    # 1. Retrieve relevant chunks from PostgreSQL using pgvector
    search_response = search_documents(
        db=db,
        query=question,
        top_k=top_k,
    )

    retrieved_chunks = search_response["results"]

    # 2. Filter chunks using the configured similarity threshold
    settings = get_settings()

    relevant_chunks = [
        result
        for result in retrieved_chunks
        if result["similarity_score"] >= settings.similarity_threshold
    ]

    logger.info(
        "RAG retrieval completed | retrieved=%s | relevant=%s | threshold=%.2f",
        len(retrieved_chunks),
        len(relevant_chunks),
        settings.similarity_threshold,
    )

    # 3. Return fallback if no sufficiently relevant chunks are found
    if not relevant_chunks:
        logger.info(
            "No relevant chunks found | question=%s",
            question,
        )

        return {
            "question": question,
            "answer": (
                "I could not find relevant information in the "
                "available rewards policy documents."
            ),
            "sources": [],
        }

    # 4. Build LLM context and source references
    context_sections = []
    sources = []

    for result in relevant_chunks:
        context_sections.append(
            f"""
Source: Document {result['document_id']},
Chunk {result['chunk_index']}

Content:
{result['content']}
"""
        )

        sources.append({
            "document_id": result["document_id"],
            "chunk_id": result["chunk_id"],
            "chunk_index": result["chunk_index"],
            "similarity_score": result["similarity_score"],
        })

    context = "\n\n".join(context_sections)

    # 5. Generate an answer using the LLM
    answer = llm_service.generate_answer(
        question=question,
        context=context,
    )

    logger.info(
        "RAG answer generated | sources=%s",
        len(sources),
    )

    # 6. Return the answer with source references
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
    }