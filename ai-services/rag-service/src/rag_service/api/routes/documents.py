
from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from rag_service.database.dependencies import get_db
from rag_service.schemas.document import DocumentUploadResponse
from rag_service.services.document_processing_service import (
    process_document_upload,
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=201,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> DocumentUploadResponse:

    result = await process_document_upload(
        db=db,
        file=file,
    )

    return DocumentUploadResponse(**result)