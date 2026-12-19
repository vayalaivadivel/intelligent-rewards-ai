import logging
from uuid import UUID

from agentic_ai.tools.customer_client import (
    CustomerClient,
    CustomerClientError,
)
from agentic_ai.tools.rag_client import (
    RAGClient,
    RAGClientError,
)

logger = logging.getLogger(__name__)


class CustomerAgent:
    """Agent responsible for retrieving and summarizing customer profiles."""

    def __init__(
        self,
        customer_client: CustomerClient | None = None,
        rag_client: RAGClient | None = None,
    ) -> None:
        self.customer_client = customer_client or CustomerClient()
        self.rag_client = rag_client or RAGClient()

    async def get_customer_summary(self, customer_id: UUID) -> dict:
        """Retrieve a customer profile and generate its natural-language summary."""

        try:
            customer = await self.customer_client.get_customer(
                customer_id
            )

            profile = {
                "customer_reference": customer["customerReference"],
                "first_name": customer["firstName"],
                "last_name": customer["lastName"],
                "status": customer["status"],
            }

            result = await self.rag_client.summarize_customer_profile(
                profile
            )

            return {
                "customer_id": str(customer_id),
                "customer_reference": profile["customer_reference"],
                "summary": result["summary"],
            }

        except (CustomerClientError, RAGClientError):
            logger.exception(
                "Customer Agent failed to generate customer summary"
            )
            raise


customer_agent = CustomerAgent()
