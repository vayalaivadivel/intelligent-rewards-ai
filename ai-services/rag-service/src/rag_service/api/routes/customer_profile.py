from fastapi import APIRouter

from rag_service.schemas.llm import (
    CustomerProfileSummaryRequest,
    CustomerProfileSummaryResponse,
)
from rag_service.services.customer_profile_service import (
    summarize_customer_profile,
)

router = APIRouter(
    prefix="/api/v1/llm/customer-profile",
    tags=["Customer Profile Summarization"],
)


@router.post(
    "/summary",
    response_model=CustomerProfileSummaryResponse,
)
def summarize_profile(
    request: CustomerProfileSummaryRequest,
):
    summary = summarize_customer_profile(request)

    return CustomerProfileSummaryResponse(
        summary=summary,
    )
