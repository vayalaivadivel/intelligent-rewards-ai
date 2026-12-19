from unittest.mock import AsyncMock

import pytest

from agentic_ai.agents.transaction_agent import TransactionAgent


@pytest.mark.asyncio
async def test_transaction_agent_replaces_unsupported_future_credit_claim():
    transaction_client = AsyncMock()
    transaction_client.get_by_reference.return_value = {
        "id": "41a563a0-859e-4a64-b144-bffa208ebc55",
        "transactionReference": "TXN-KONG-1001",
        "cardNetwork": "VISA",
        "merchantName": "Demo Store",
        "transactionAmount": 1250.0,
        "currency": "INR",
        "transactionStatus": "APPROVED",
        "rewardStatus": "PENDING",
        "transactionTimestamp": "2026-12-02T15:00:00Z",
    }

    rag_client = AsyncMock()
    rag_client.generate.return_value = {
        "answer": (
            "Your points may be credited once the reward status changes "
            "to confirmed. Please monitor your account."
        )
    }

    agent = TransactionAgent(transaction_client, rag_client)
    result = await agent.answer_question(
        "Why have I not received points for transaction TXN-KONG-1001?"
    )

    assert result["transaction"]["reward_status"] == "PENDING"
    assert "does not establish whether or when" in result["answer"]
    assert "may be credited" not in result["answer"]
