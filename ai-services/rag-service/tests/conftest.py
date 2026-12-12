
from pathlib import Path

import pytest

from dotenv import dotenv_values
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from rag_service.database.dependencies import get_db
from rag_service.core.exceptions import (
    internal_server_error_handler,
    validation_exception_handler,
)
from rag_service.core.middleware import request_id_middleware


class TestRequest(BaseModel):
    name: str


@pytest.fixture
def test_app():
    app = FastAPI()

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        internal_server_error_handler,
    )

    app.middleware("http")(request_id_middleware)

    @app.post("/test-validation")
    async def test_validation(payload: TestRequest):
        return {"message": f"Hello {payload.name}"}

    @app.get("/test-error")
    async def test_error():
        raise RuntimeError("Simulated internal server failure")

    return app


@pytest.fixture
def client(test_app):
    return TestClient(test_app)


@pytest.fixture
def error_client(test_app):
    return TestClient(
        test_app,
        raise_server_exceptions=False,
    )


@pytest.fixture(scope="session")
def test_engine():
    env_file = Path(__file__).resolve().parents[1] / ".env.test"
    test_config = dotenv_values(env_file)

    database_url = test_config.get("RAG_TEST_DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "RAG_TEST_DATABASE_URL is missing from .env.test"
        )

    parsed_url = make_url(database_url)
    database_name = parsed_url.database

    if database_name != "intelligent_rewards_rag_test":
        raise RuntimeError(
            "Tests must use intelligent_rewards_rag_test. "
            f"Found: {database_name}"
        )

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
    )

    yield engine

    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    TestSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    db = TestSessionLocal()

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def app_db_override(db_session):
    from rag_service.main import app

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    yield

    app.dependency_overrides.pop(get_db, None)
