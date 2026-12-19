import logging
from uuid import UUID

import httpx

from agentic_ai.core.config import get_settings

logger = logging.getLogger(__name__)


class CustomerClientError(Exception):
    """Raised when communication with Customer Service fails."""


class CustomerClient:
    """HTTP client for communicating with Customer Service."""

    def __init__(self) -> None:
        settings = get_settings()

        self.base_url = settings.customer_service_url.rstrip("/")
        self.timeout = 30.0

    async def get_customer(self, customer_id: UUID) -> dict:
        """Retrieve a customer profile using its UUID."""

        url = f"{self.base_url}/api/v1/customers/{customer_id}"

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:
                response = await client.get(url)

                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException as exc:
            logger.error("Customer service request timed out")
            raise CustomerClientError(
                "Customer service request timed out"
            ) from exc

        except httpx.HTTPStatusError as exc:
            logger.error(
                "Customer service returned HTTP %s",
                exc.response.status_code,
            )
            raise CustomerClientError(
                f"Customer service returned HTTP {exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:
            logger.error("Unable to connect to Customer Service")
            raise CustomerClientError(
                "Unable to connect to Customer Service"
            ) from exc


customer_client = CustomerClient()
