from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from rag_service.database.dependencies import get_db
from rag_service.schemas.semantic_search import (
    SemanticSearchRequest,
    SemanticSearchResponse,
)
from rag_service.services.semantic_search_service import search_documents


router = APIRouter(
    prefix="/api/v1/search",
    tags=["Semantic Search"],
)


@router.post(
    "",
    response_model=SemanticSearchResponse,
)
def semantic_search(
    request: SemanticSearchRequest,
    db: Session = Depends(get_db),
) -> SemanticSearchResponse:

    result = search_documents(
        db=db,
        query=request.query,
        top_k=request.top_k,
    )

    return SemanticSearchResponse(**result)
