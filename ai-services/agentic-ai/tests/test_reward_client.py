from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
import respx

from agentic_ai.tools import reward_client as module
from agentic_ai.tools.reward_client import (
    RewardClient,
    RewardClientError,
    RewardNotFoundError,
)

BASE_URL = "http://reward-service"
CUSTOMER_ID = uuid4()
TRANSACTION_ID = uuid4()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        module,
        "get_settings",
        lambda: SimpleNamespace(reward_service_url=BASE_URL),
    )
    return RewardClient()


@pytest.mark.asyncio
async def test_get_by_transaction_success(client):
    expected = {
        "transactionId": str(TRANSACTION_ID),
        "pointsEarned": 50,
    }

    with respx.mock(base_url=BASE_URL) as router:
        route = router.get(f"/api/v1/rewards/transaction/{TRANSACTION_ID}").mock(
            return_value=httpx.Response(
                200,
                json=expected,
            )
        )

        result = await client.get_by_transaction(TRANSACTION_ID)

    assert result == expected
    assert route.called


@pytest.mark.asyncio
async def test_get_by_customer_success(client):
    expected = [
        {
            "customerId": str(CUSTOMER_ID),
            "pointsEarned": 50,
        }
    ]

    with respx.mock(base_url=BASE_URL) as router:
        route = router.get(f"/api/v1/rewards/customer/{CUSTOMER_ID}").mock(
            return_value=httpx.Response(
                200,
                json=expected,
            )
        )

        result = await client.get_by_customer(CUSTOMER_ID)

    assert result == expected
    assert route.called


@pytest.mark.asyncio
async def test_get_handles_reward_not_found(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(f"/api/v1/rewards/transaction/{TRANSACTION_ID}").mock(
            return_value=httpx.Response(
                404,
                json={
                    "detail": (
                        "Reward not found for transaction: " f"{TRANSACTION_ID}"
                    ),
                    "status": 404,
                    "title": "Reward Not Found",
                },
            )
        )

        with pytest.raises(
            RewardNotFoundError,
            match="Reward not found",
        ):
            await client.get_by_transaction(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_handles_server_error(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(f"/api/v1/rewards/transaction/{TRANSACTION_ID}").mock(
            return_value=httpx.Response(500)
        )

        with pytest.raises(
            RewardClientError,
            match="HTTP 500",
        ):
            await client.get_by_transaction(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_handles_timeout(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(f"/api/v1/rewards/transaction/{TRANSACTION_ID}").mock(
            side_effect=httpx.TimeoutException("Request timed out")
        )

        with pytest.raises(
            RewardClientError,
            match="timed out",
        ):
            await client.get_by_transaction(TRANSACTION_ID)


@pytest.mark.asyncio
async def test_get_handles_connection_error(client):
    with respx.mock(base_url=BASE_URL) as router:
        router.get(f"/api/v1/rewards/transaction/{TRANSACTION_ID}").mock(
            side_effect=httpx.ConnectError("Connection refused")
        )

        with pytest.raises(
            RewardClientError,
            match="Unable to connect",
        ):
            await client.get_by_transaction(TRANSACTION_ID)
