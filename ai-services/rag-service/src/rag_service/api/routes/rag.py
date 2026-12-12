import logging

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from rag_service.database.dependencies import get_db
from rag_service.schemas.rag import (
    RAGQuestionRequest,
    RAGQuestionResponse,
)
from rag_service.services.rag_service import ask_question

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/rag",
    tags=["RAG Question Answering"],
)


@router.post(
    "/ask",
    response_model=RAGQuestionResponse,
)
def ask_rag_question(
    request: RAGQuestionRequest,
    db: Session = Depends(get_db),
):
    return ask_question(
        db=db,
        question=request.question,
        top_k=request.top_k,
    )
