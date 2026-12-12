from fastapi import FastAPI

from rewards_agent.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)


@app.get("/health")
def health_check():
    return {
        "service": "rewards-agent",
        "status": "UP",
        "environment": settings.environment,
    }
