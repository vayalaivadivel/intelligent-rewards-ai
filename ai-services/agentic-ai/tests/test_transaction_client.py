from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
import respx

from agentic_ai.tools import transaction_client as module
from agentic_ai.tools.transaction_client import (
    TransactionClient,
    TransactionClientError,
)

BASE_URL = "http://transaction-service"
TRANSACTION_ID = uuid4()
REFERENCE = "TXN-TEST-001"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        module,
        "get_settings",
        lambda: SimpleNamespace(
            transaction_service_url=BASE_URL
        ),
    )
    return TransactionClient()


@pytest.mark.asyncio
async def test_get_transaction_success(client):
    expected = {"id": str(TRANSACTION_ID)}

    with respx.mock(base_url=BASE_URL) as router:
        route = router.get(
            f"/api/v1/transactions/{TRANSACTION_ID}"
        ).mock(return_value=httpx.Response(200, json=expected))

        result = await client.get_transaction(TRANSACTION_ID)

    assert result == expected
    assert route.called


@pytest.mark.asyncio
async def test_get_by_reference_success(client):
    expected = {"transactionReference": REFERENCE}

    with respx.mock(base_url=BASE_URL) as router:
        route = router.get(
            f"/api/v1/transactions/reference/{REFERENCE}"
        ).mock(return_value=httpx.Response(200, json=expected))

        result = await client.get_by_reference(REFERENCE)

    assert result == expected
    assert route.called


@pytest.mark.asyncio
async def test_get_handles_http_status_error(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(
            f"/api/v1/transactions/{TRANSACTION_ID}"
        ).mock(return_value=httpx.Response(404))

        with pytest.raises(
            TransactionClientError, match="HTTP 404"
        ):
            await client.get_transaction(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_handles_timeout(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(
            f"/api/v1/transactions/{TRANSACTION_ID}"
        ).mock(
            side_effect=httpx.TimeoutException("Request timed out")
        )

        with pytest.raises(
            TransactionClientError, match="timed out"
        ):
            await client.get_transaction(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_handles_connection_error(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(
            f"/api/v1/transactions/{TRANSACTION_ID}"
        ).mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        with pytest.raises(
            TransactionClientError, match="Unable to connect"
        ):
            await client.get_transaction(TRANSACTION_ID)
