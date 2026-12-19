from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from agentic_ai.agents.transaction_agent import TransactionAgent
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.transaction_client import TransactionClientError

REFERENCE = "TXN-E2E-ACTIVE-20261205-001"

TRANSACTION = {
    "id": str(uuid4()),
    "transactionReference": REFERENCE,
    "customerId": str(uuid4()),
    "cardNetwork": "MASTERCARD",
    "merchantId": "MERCHANT-1001",
    "merchantName": "Demo Electronics",
    "transactionAmount": "5000.00",
    "currency": "INR",
    "transactionStatus": "APPROVED",
    "rewardStatus": "APPROVED",
    "transactionTimestamp": "2026-12-05T07:10:00Z",
    "createdAt": "2026-12-05T07:05:40Z",
}


@pytest.mark.asyncio
async def test_get_transaction():
    transaction_id = uuid4()
    expected = {"id": str(transaction_id)}
    client = AsyncMock()
    client.get_transaction.return_value = expected

    agent = TransactionAgent(transaction_client=client)
    result = await agent.get_transaction(transaction_id)

    assert result == expected
    client.get_transaction.assert_awaited_once_with(transaction_id)


@pytest.mark.asyncio
async def test_get_transaction_error():
    client = AsyncMock()
    client.get_transaction.side_effect = TransactionClientError("HTTP 404")
    agent = TransactionAgent(transaction_client=client)

    with pytest.raises(TransactionClientError):
        await agent.get_transaction(uuid4())


@pytest.mark.asyncio
async def test_get_by_reference():
    client = AsyncMock()
    client.get_by_reference.return_value = {"transactionReference": REFERENCE}
    agent = TransactionAgent(transaction_client=client)

    result = await agent.get_by_reference(REFERENCE)

    assert result["transactionReference"] == REFERENCE
    client.get_by_reference.assert_awaited_once_with(REFERENCE)


@pytest.mark.asyncio
async def test_answer_question_generates_natural_language():
    transaction_client = AsyncMock()
    transaction_client.get_by_reference.return_value = TRANSACTION

    rag_client = AsyncMock()
    rag_client.generate.return_value = {
        "answer": (
            "Your ₹5,000 transaction at Demo Electronics "
            "was approved. Its reward status is also approved."
        )
    }

    agent = TransactionAgent(transaction_client, rag_client)

    result = await agent.answer_question(
        f"What happened to my transaction {REFERENCE}?"
    )

    # Verify transaction UUID is exposed for LangGraph orchestration.
    assert result["transaction_id"] == TRANSACTION["id"]

    assert result["transaction_reference"] == REFERENCE
    assert "₹5,000" in result["answer"]
    assert result["transaction"]["transaction_status"] == "APPROVED"

    transaction_client.get_by_reference.assert_awaited_once_with(REFERENCE)
    rag_client.generate.assert_awaited_once()


@pytest.mark.asyncio
async def test_answer_question_requires_transaction_reference():
    agent = TransactionAgent(
        transaction_client=AsyncMock(),
        rag_client=AsyncMock(),
    )

    with pytest.raises(ValueError, match="transaction reference"):
        await agent.answer_question("What happened to my recent transaction?")


@pytest.mark.asyncio
async def test_answer_question_does_not_call_llm_when_transaction_missing():
    transaction_client = AsyncMock()
    transaction_client.get_by_reference.side_effect = TransactionClientError("HTTP 404")
    rag_client = AsyncMock()

    agent = TransactionAgent(transaction_client, rag_client)

    with pytest.raises(TransactionClientError):
        await agent.answer_question(f"Explain transaction {REFERENCE}")

    rag_client.generate.assert_not_called()


@pytest.mark.asyncio
async def test_answer_question_handles_llm_failure():
    transaction_client = AsyncMock()
    transaction_client.get_by_reference.return_value = TRANSACTION

    rag_client = AsyncMock()
    rag_client.generate.side_effect = RAGClientError("LLM unavailable")

    agent = TransactionAgent(transaction_client, rag_client)

    with pytest.raises(RAGClientError):
        await agent.answer_question(f"Explain transaction {REFERENCE}")