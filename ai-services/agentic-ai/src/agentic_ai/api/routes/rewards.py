from uuid import UUID

from fastapi import APIRouter, HTTPException

from agentic_ai.agents.reward_agent import reward_agent
from agentic_ai.schemas.reward import RewardResponse
from agentic_ai.schemas.reward_question import (
    RewardQuestionRequest,
    RewardQuestionResponse,
)
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.reward_client import RewardClientError

router = APIRouter(
    prefix="/api/v1/agents/rewards",
    tags=["Reward Agent"],
)


def handle_reward_error(exc: RewardClientError):
    status = 404 if "HTTP 404" in str(exc) else 502
    return HTTPException(
        status_code=status,
        detail="Unable to retrieve reward information from Reward Service.",
    )


@router.get(
    "/transaction/{transaction_id}",
    response_model=RewardResponse,
)
async def get_reward_by_transaction(transaction_id: UUID):
    try:
        return await reward_agent.get_by_transaction(transaction_id)
    except RewardClientError as exc:
        raise handle_reward_error(exc) from exc


@router.get(
    "/customer/{customer_id}",
    response_model=list[RewardResponse],
)
async def get_rewards_by_customer(customer_id: UUID):
    try:
        return await reward_agent.get_by_customer(customer_id)
    except RewardClientError as exc:
        raise handle_reward_error(exc) from exc


@router.post(
    "/ask",
    response_model=RewardQuestionResponse,
)
async def ask_reward_question(request: RewardQuestionRequest):
    try:
        return await reward_agent.answer_question(
            question=request.question,
            customer_id=request.customer_id,
            transaction_id=request.transaction_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except RewardClientError as exc:
        raise handle_reward_error(exc) from exc

    except RAGClientError as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to generate a reward explanation.",
        ) from exc
