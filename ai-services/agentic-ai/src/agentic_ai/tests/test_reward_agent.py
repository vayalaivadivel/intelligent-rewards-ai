from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from agentic_ai.agents.reward_agent import RewardAgent
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.reward_client import (
    RewardClientError,
    RewardNotFoundError,
)

CUSTOMER_ID = uuid4()
TRANSACTION_ID = uuid4()

REWARD = {
    "id": str(uuid4()),
    "rewardReference": "RWD-123456789ABC",
    "transactionId": str(TRANSACTION_ID),
    "customerId": str(CUSTOMER_ID),
    "transactionAmount": "5000.00",
    "currency": "INR",
    "pointsEarned": 50,
    "rewardStatus": "CALCULATED",
    "createdAt": "2026-12-14T10:00:00Z",
    "updatedAt": "2026-12-14T10:00:00Z",
}


@pytest.mark.asyncio
async def test_get_by_transaction():
    client = AsyncMock()
    client.get_by_transaction.return_value = REWARD

    agent = RewardAgent(reward_client=client)
    result = await agent.get_by_transaction(TRANSACTION_ID)

    assert result == REWARD
    client.get_by_transaction.assert_awaited_once_with(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_by_customer():
    client = AsyncMock()
    client.get_by_customer.return_value = [REWARD]

    agent = RewardAgent(reward_client=client)
    result = await agent.get_by_customer(CUSTOMER_ID)

    assert result == [REWARD]
    client.get_by_customer.assert_awaited_once_with(CUSTOMER_ID)


@pytest.mark.asyncio
async def test_answer_transaction_reward_question():
    reward_client = AsyncMock()
    reward_client.get_by_transaction.return_value = REWARD

    rag_client = AsyncMock()
    rag_client.generate.return_value = {
        "answer": "Your transaction earned 50 reward points."
    }

    agent = RewardAgent(reward_client, rag_client)

    result = await agent.answer_question(
        question="How many points did I earn?",
        transaction_id=TRANSACTION_ID,
    )

    assert result["answer"] == "Your transaction earned 50 reward points."
    assert result["rewards"][0]["points_earned"] == 50
    assert result["transaction_id"] == TRANSACTION_ID
    assert result["reward_record_found"] is True
    assert result["lookup_status"] == "FOUND"

    rag_client.generate.assert_awaited_once()


@pytest.mark.asyncio
async def test_answer_customer_reward_history():
    reward_client = AsyncMock()
    reward_client.get_by_customer.return_value = [REWARD]

    rag_client = AsyncMock()
    rag_client.generate.return_value = {
        "answer": "The customer has one reward record with 50 points earned."
    }

    agent = RewardAgent(reward_client, rag_client)

    result = await agent.answer_question(
        question="Explain my reward history.",
        customer_id=CUSTOMER_ID,
    )

    assert len(result["rewards"]) == 1
    assert result["rewards"][0]["reward_status"] == "CALCULATED"
    assert result["reward_record_found"] is True
    assert result["lookup_status"] == "FOUND"

    reward_client.get_by_customer.assert_awaited_once_with(CUSTOMER_ID)
    rag_client.generate.assert_awaited_once()


@pytest.mark.asyncio
async def test_answer_requires_exactly_one_identifier():
    agent = RewardAgent(AsyncMock(), AsyncMock())

    with pytest.raises(ValueError, match="exactly one"):
        await agent.answer_question("Explain my rewards.")

    with pytest.raises(ValueError, match="exactly one"):
        await agent.answer_question(
            "Explain my rewards.",
            customer_id=CUSTOMER_ID,
            transaction_id=TRANSACTION_ID,
        )


@pytest.mark.asyncio
async def test_reward_not_found_returns_business_finding():
    reward_client = AsyncMock()
    reward_client.get_by_transaction.side_effect = RewardNotFoundError(
        "Reward record not found"
    )

    rag_client = AsyncMock()
    agent = RewardAgent(reward_client, rag_client)

    result = await agent.answer_question(
        question="Why have I not received reward points?",
        transaction_id=TRANSACTION_ID,
    )

    assert result["reward_record_found"] is False
    assert result["lookup_status"] == "NOT_FOUND"
    assert result["rewards"] == []
    assert result["transaction_id"] == TRANSACTION_ID
    assert "No reward record exists" in result["answer"]

    # Missing reward is a business finding, so no LLM call is needed.
    rag_client.generate.assert_not_awaited()


@pytest.mark.asyncio
async def test_reward_service_error_is_propagated():
    reward_client = AsyncMock()
    reward_client.get_by_transaction.side_effect = RewardClientError(
        "Reward Service returned HTTP 500"
    )

    rag_client = AsyncMock()
    agent = RewardAgent(reward_client, rag_client)

    with pytest.raises(RewardClientError):
        await agent.answer_question(
            "Explain my reward.",
            transaction_id=TRANSACTION_ID,
        )

    rag_client.generate.assert_not_awaited()


@pytest.mark.asyncio
async def test_answer_handles_llm_failure():
    reward_client = AsyncMock()
    reward_client.get_by_transaction.return_value = REWARD

    rag_client = AsyncMock()
    rag_client.generate.side_effect = RAGClientError("LLM unavailable")

    agent = RewardAgent(reward_client, rag_client)

    with pytest.raises(RAGClientError):
        await agent.answer_question(
            "Explain my reward.",
            transaction_id=TRANSACTION_ID,
        )
