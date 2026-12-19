from agentic_ai.api.routes.orchestration import router as orchestration_router
from fastapi import FastAPI

from agentic_ai.api.routes.rewards_policy import router as rewards_policy_router
from agentic_ai.api.routes.customer import router as customer_router
from agentic_ai.api.routes.transactions import router as transactions_router
from agentic_ai.api.routes.rewards import router as rewards_router
from agentic_ai.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.include_router(rewards_policy_router)
app.include_router(customer_router)
app.include_router(transactions_router)
app.include_router(rewards_router)


@app.get("/health")
def health_check():
    return {
        "service": "agentic-ai",
        "status": "UP",
        "environment": settings.environment,
    }

app.include_router(orchestration_router)
