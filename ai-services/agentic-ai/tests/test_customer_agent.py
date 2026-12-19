from uuid import UUID
from unittest.mock import AsyncMock

import pytest

from agentic_ai.agents.customer_agent import CustomerAgent
from agentic_ai.tools.customer_client import CustomerClientError
from agentic_ai.tools.rag_client import RAGClientError


CUSTOMER_ID = UUID("87fa2b80-6ea8-4ad4-92e6-9148fb6b3a13")


@pytest.fixture
def customer_client():
    from unittest.mock import MagicMock
    return MagicMock()


@pytest.fixture
def rag_client():
    from unittest.mock import MagicMock
    return MagicMock()


@pytest.mark.asyncio
async def test_get_customer_summary(customer_client, rag_client):
    customer_client.get_customer = AsyncMock(
        return_value={
            "id": str(CUSTOMER_ID),
            "customerReference": "CUST-1001",
            "firstName": "John",
            "lastName": "Smith",
            "email": "john@example.com",
            "phoneNumber": "1234567890",
            "status": "ACTIVE",
        }
    )

    rag_client.summarize_customer_profile = AsyncMock(
        return_value={
            "summary": "John Smith is an active customer."
        }
    )

    agent = CustomerAgent(customer_client, rag_client)

    result = await agent.get_customer_summary(CUSTOMER_ID)

    assert result == {
        "customer_id": str(CUSTOMER_ID),
        "customer_reference": "CUST-1001",
        "summary": "John Smith is an active customer.",
    }

    customer_client.get_customer.assert_awaited_once_with(CUSTOMER_ID)

    rag_client.summarize_customer_profile.assert_awaited_once_with(
        {
            "customer_reference": "CUST-1001",
            "first_name": "John",
            "last_name": "Smith",
            "status": "ACTIVE",
        }
    )


@pytest.mark.asyncio
async def test_customer_service_failure(customer_client, rag_client):
    customer_client.get_customer = AsyncMock(
        side_effect=CustomerClientError(
            "Customer service returned HTTP 404"
        )
    )

    agent = CustomerAgent(customer_client, rag_client)

    with pytest.raises(CustomerClientError):
        await agent.get_customer_summary(CUSTOMER_ID)

    rag_client.summarize_customer_profile.assert_not_called()


@pytest.mark.asyncio
async def test_rag_service_failure(customer_client, rag_client):
    customer_client.get_customer = AsyncMock(
        return_value={
            "customerReference": "CUST-1001",
            "firstName": "John",
            "lastName": "Smith",
            "status": "ACTIVE",
        }
    )

    rag_client.summarize_customer_profile = AsyncMock(
        side_effect=RAGClientError(
            "Unable to connect to RAG service"
        )
    )

    agent = CustomerAgent(customer_client, rag_client)

    with pytest.raises(RAGClientError):
        await agent.get_customer_summary(CUSTOMER_ID)
