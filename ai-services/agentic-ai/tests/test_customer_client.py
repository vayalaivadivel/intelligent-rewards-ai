import httpx
import pytest
import respx
from uuid import UUID

from agentic_ai.tools.customer_client import (
    CustomerClient,
    CustomerClientError,
)


CUSTOMER_ID = UUID("87fa2b80-6ea8-4ad4-92e6-9148fb6b3a13")
CUSTOMER_URL = (
    f"http://localhost:8081/api/v1/customers/{CUSTOMER_ID}"
)


@pytest.mark.asyncio
@respx.mock
async def test_get_customer_returns_profile():
    expected_response = {
        "id": str(CUSTOMER_ID),
        "customerReference": "CUST-1001",
        "firstName": "John",
        "lastName": "Smith",
        "email": "john@example.com",
        "phoneNumber": "1234567890",
        "status": "ACTIVE",
    }

    route = respx.get(CUSTOMER_URL).mock(
        return_value=httpx.Response(
            200,
            json=expected_response,
        )
    )

    client = CustomerClient()
    result = await client.get_customer(CUSTOMER_ID)

    assert route.called
    assert result == expected_response


@pytest.mark.asyncio
@respx.mock
async def test_get_customer_handles_http_error():
    respx.get(CUSTOMER_URL).mock(
        return_value=httpx.Response(404)
    )

    client = CustomerClient()

    with pytest.raises(CustomerClientError, match="HTTP 404"):
        await client.get_customer(CUSTOMER_ID)


@pytest.mark.asyncio
@respx.mock
async def test_get_customer_handles_connection_error():
    respx.get(CUSTOMER_URL).mock(
        side_effect=httpx.ConnectError("Connection refused")
    )

    client = CustomerClient()

    with pytest.raises(
        CustomerClientError,
        match="Unable to connect to Customer Service",
    ):
        await client.get_customer(CUSTOMER_ID)


@pytest.mark.asyncio
@respx.mock
async def test_get_customer_handles_timeout():
    respx.get(CUSTOMER_URL).mock(
        side_effect=httpx.ReadTimeout("Request timed out")
    )

    client = CustomerClient()

    with pytest.raises(
        CustomerClientError,
        match="Customer service request timed out",
    ):
        await client.get_customer(CUSTOMER_ID)
