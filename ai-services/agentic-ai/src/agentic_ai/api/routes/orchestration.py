from fastapi import APIRouter, HTTPException

from agentic_ai.graph.supervisor import (
    SupervisorRoutingError,
    orchestrate,
)
from agentic_ai.schemas.orchestration import (
    OrchestrationRequest,
    OrchestrationResponse,
)
from agentic_ai.tools.customer_client import CustomerClientError
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.reward_client import RewardClientError
from agentic_ai.tools.transaction_client import TransactionClientError

router = APIRouter(
    prefix="/api/v1/agents",
    tags=["LangGraph Supervisor"],
)


@router.post(
    "/orchestrate",
    response_model=OrchestrationResponse,
)
async def orchestrate_request(request: OrchestrationRequest):
    try:
        return await orchestrate(
            question=request.question,
            customer_id=request.customer_id,
            transaction_id=request.transaction_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except CustomerClientError as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve customer information.",
        ) from exc

    except TransactionClientError as exc:
        status = 404 if "HTTP 404" in str(exc) else 502
        raise HTTPException(
            status_code=status,
            detail="Unable to retrieve transaction information.",
        ) from exc

    except RewardClientError as exc:
        status = 404 if "HTTP 404" in str(exc) else 502
        raise HTTPException(
            status_code=status,
            detail="Unable to retrieve reward information.",
        ) from exc

    except RAGClientError as exc:
        raise HTTPException(
            status_code=503,
            detail="The AI response service is temporarily unavailable.",
        ) from exc

    except SupervisorRoutingError as exc:
        raise HTTPException(
            status_code=503,
            detail="The request routing service is temporarily unavailable.",
        ) from exc
