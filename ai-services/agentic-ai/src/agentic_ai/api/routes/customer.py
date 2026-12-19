from uuid import UUID

from fastapi import APIRouter, HTTPException

from agentic_ai.agents.customer_agent import customer_agent
from agentic_ai.schemas.customer import CustomerSummaryResponse
from agentic_ai.tools.customer_client import CustomerClientError
from agentic_ai.tools.rag_client import RAGClientError

router = APIRouter(
    prefix="/api/v1/agents/customers",
    tags=["Customer Agent"],
)


@router.get(
    "/{customer_id}/summary",
    response_model=CustomerSummaryResponse,
)
async def get_customer_summary(customer_id: UUID):
    try:
        return await customer_agent.get_customer_summary(customer_id)

    except CustomerClientError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve customer profile from Customer Service.",
        ) from exc

    except RAGClientError as exc:
        raise HTTPException(
            status_code=503,
            detail="Customer profile summarization service is temporarily unavailable.",
        ) from exc
