from uuid import UUID

from fastapi import APIRouter, HTTPException

from agentic_ai.agents.transaction_agent import transaction_agent
from agentic_ai.schemas.transaction import TransactionResponse
from agentic_ai.schemas.transaction_question import (
    TransactionQuestionRequest,
    TransactionQuestionResponse,
)
from agentic_ai.tools.rag_client import RAGClientError
from agentic_ai.tools.transaction_client import TransactionClientError

router = APIRouter(
    prefix="/api/v1/agents/transactions",
    tags=["Transaction Agent"],
)


def handle_transaction_error(exc: TransactionClientError):
    status = 404 if "HTTP 404" in str(exc) else 502
    return HTTPException(
        status_code=status,
        detail="Unable to retrieve transaction from Transaction Service.",
    )


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(transaction_id: UUID):
    try:
        return await transaction_agent.get_transaction(transaction_id)
    except TransactionClientError as exc:
        raise handle_transaction_error(exc) from exc


@router.get("/reference/{reference}", response_model=TransactionResponse)
async def get_transaction_by_reference(reference: str):
    try:
        return await transaction_agent.get_by_reference(reference)
    except TransactionClientError as exc:
        raise handle_transaction_error(exc) from exc


@router.post(
    "/ask",
    response_model=TransactionQuestionResponse,
)
async def ask_transaction_question(
    request: TransactionQuestionRequest,
):
    try:
        return await transaction_agent.answer_question(
            request.question
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except TransactionClientError as exc:
        raise handle_transaction_error(exc) from exc

    except RAGClientError as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to generate a transaction explanation.",
        ) from exc
