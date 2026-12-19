from fastapi import APIRouter, HTTPException

from agentic_ai.agents.rewards_policy_agent import rewards_policy_agent
from agentic_ai.schemas.rewards_policy import (
    RewardsPolicyRequest,
    RewardsPolicyResponse,
)
from agentic_ai.tools.rag_client import RAGClientError

router = APIRouter(
    prefix="/api/v1/agents/rewards-policy",
    tags=["Rewards Policy Agent"],
)


@router.post(
    "/ask",
    response_model=RewardsPolicyResponse,
)
async def ask_rewards_policy(
    request: RewardsPolicyRequest,
):
    try:
        result = await rewards_policy_agent.answer(
            question=request.question
        )
        return result

    except RAGClientError as exc:
        raise HTTPException(
            status_code=503,
            detail="Rewards policy service is temporarily unavailable.",
        ) from exc
