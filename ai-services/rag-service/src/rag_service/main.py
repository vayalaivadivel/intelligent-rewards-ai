import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from rag_service.api.routes.rag import router as rag_router
from rag_service.api.routes.documents import router as documents_router
from rag_service.core.config import get_settings
from rag_service.core.exceptions import (
    internal_server_error_handler,
    validation_exception_handler,
)
from rag_service.api.routes.semantic_search import (
    router as semantic_search_router,
)

from rag_service.core.logging import configure_logging
from rag_service.core.middleware import request_id_middleware

from rag_service.api.routes.customer_profile import (
    router as customer_profile_router,
)
configure_logging()

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "Starting %s in %s environment",
        settings.app_name,
        settings.environment,
    )

    yield

    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description="Retrieval-Augmented Generation service for the Intelligent Rewards platform.",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    Exception,
    internal_server_error_handler,
)

app.middleware("http")(request_id_middleware)

app.include_router(documents_router)
app.include_router(semantic_search_router)
app.include_router(rag_router)
from rag_service.api.routes.llm import router as llm_router

app.include_router(llm_router)
app.include_router(customer_profile_router)

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "UP",
        "service": "rag-service",
        "version": settings.app_version,
        "environment": settings.environment,
    }
